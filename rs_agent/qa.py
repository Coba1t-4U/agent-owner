# -*- coding: utf-8 -*-
"""基于证据的问答：把 result.json 压缩成事实上下文，再交给本地模型。

硬规矩（与承载力智能体一致）：
* 数字只来自 result.json，模型只许复述；
* 模型不可用时，退回固定模板回答，并明确标注来源是「规则」而非模型。
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from . import kb as kbmod
from . import llm


def build_context(result: dict) -> str:
    """把结果压成短上下文：只保留模型回答需要的数字与结论。"""
    s = result.get("summary", {})
    snap = result.get("snapshot", {})
    lines = [
        "算例：%s（基准电压 %s kV）" % (result["case"]["name"], result["case"]["base_kv"]),
        "故障支路：%s" % result.get("fault", {}).get("branch", "未指定"),
        "失电母线：%s" % ("、".join(snap.get("dead_buses", [])) or "无"),
        "候选数：%s；可复核 %s；条件 %s；否决 %s" % (
            s.get("candidate_count", 0), s.get("reviewable", 0),
            s.get("conditional", 0), s.get("rejected", 0)),
    ]
    for c in result.get("candidates", [])[:6]:
        gates = "；".join("%s=%s" % (g["gate"], g["verdict"]) for g in c.get("gates", []))
        reasons = []
        for g in c.get("gates", []):
            for r in g.get("reasons", [])[:2]:
                reasons.append(r.get("detail", ""))
        lines.append(
            "候选 %s：经联络 %s 恢复 %.0f kW（重要负荷 %.0f kW），结论 %s，门禁 %s%s"
            % (c["id"], c["tie_id"], c["restored_load_kw"], c["restored_essential_kw"],
               c["conclusion"], gates,
               ("；问题：" + "；".join(reasons)) if reasons else "")
        )
    lines.append("说明：结论为 conditional 表示尚有未判定项（如保护定值），不得视为可执行。")
    return "\n".join(lines)


def answer(question: str, result: dict, allow_llm: bool = True, use_kb: bool = True,
           kb_filter: list[int] | None = None) -> dict:
    """证据 + 知识库 → 模型；模型不可用时退回规则模板。"""
    ctx = build_context(result)
    hits = kbmod.search(question, 4, kb_filter) if use_kb else []
    kb_ctx = kbmod.build_context(question, 4, doc_ids=kb_filter) if hits else ""
    prompt_ctx = ctx
    if kb_ctx:
        prompt_ctx += ("\n\n【知识库片段：只用于方法、定义与流程说明，"
                       "禁止把其中的示例数值当作本次运行结果】\n" + kb_ctx)
    if allow_llm:
        r = llm.chat(question, prompt_ctx)
        if r.get("text"):
            return {
                "answer": r["text"],
                "source": r.get("source") or "local",
                "model": r.get("model"),
                "kb_refs": [{"title": h["title"], "seq": h["seq"] + 1} for h in hits],
                "context": prompt_ctx,
            }
    refs = "；".join("%s 第%d段" % (h["title"], h["seq"] + 1) for h in hits[:3])
    ans = _rule_answer(question, result)
    if refs:
        ans += "\n（检索到的资料：%s）" % refs
    return {"answer": ans, "source": "rule", "kb_refs": [{"title": h["title"], "seq": h["seq"] + 1} for h in hits],
            "context": prompt_ctx}


def _rule_answer(question: str, result: dict) -> str:
    s = result.get("summary", {})
    cands = result.get("candidates", [])
    if not cands:
        return "本次运行没有生成候选方案，原因：%s。" % s.get("text", "未找到可行转供路径")
    best = cands[0]
    parts = [
        "本次共 %d 个候选，最优为 %s（经联络 %s），可恢复 %.0f kW，其中重要负荷 %.0f kW。"
        % (len(cands), best["id"], best["tie_id"], best["restored_load_kw"], best["restored_essential_kw"]),
        "该候选结论为 %s：%s。" % (best["conclusion"], best["conclusion_note"]),
    ]
    for g in best.get("gates", []):
        if g["verdict"] != "pass":
            parts.append("%s %s：%s。" % (g["gate"], g["name"], g["verdict"]))
    parts.append("（本地模型不可用，本回答由规则模板生成。）")
    return "".join(parts)