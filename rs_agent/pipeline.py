# -*- coding: utf-8 -*-
"""转供分析主流程：断面 → 隔离 → 候选 → 三相校核 → 门禁 → 证据。"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from . import __version__
from .candidates import search_transfers
from .checks import (
    aggregate,
    gate_g2_ampacity,
    gate_g2_powerflow,
    gate_g3_protection,
    gate_g4_operation,
)
from .model import load_case
from .opendss_engine import engine_info, solve
from .topology import energized_buses, isolation_check, radial_check


def analyze(case_dir, out_dir=None, save_dss: bool = True) -> dict:
    case_dir = Path(case_dir)
    out = Path(out_dir) if out_dir else None
    net, status, fault, rules = load_case(case_dir)
    started = time.time()

    g1 = isolation_check(net, status, fault)
    g4_base = radial_check(net, status)
    live = energized_buses(net, status)
    dead = sorted(b for b in net.buses if b not in live)

    result: dict[str, Any] = {
        "schema_version": "rs-result/0.1",
        "agent_version": __version__,
        "case": {"path": str(case_dir), "name": net.name, "base_kv": net.base_kv},
        "snapshot": {
            "closed": sorted(b for b, s in status.items() if s),
            "open": sorted(b for b, s in status.items() if not s),
            "energized_buses": sorted(live),
            "dead_buses": dead,
        },
        "fault": fault,
        "rules": rules,
        "engine": engine_info(),
        "gates": [g1, g4_base],
        "candidates": [],
        "summary": {},
    }

    if g1["verdict"] != "pass":
        result["summary"] = {
            "conclusion": "blocked",
            "text": "故障隔离未成立，不进入候选搜索",
            "elapsed_s": round(time.time() - started, 3),
        }
        _write(result, out, save_dss)
        return result

    cands = search_transfers(net, status, fault, rules)
    for cand in cands:
        dss_path = None
        if out is not None and save_dss:
            dss_path = out / "dss" / (cand.id + ".dss")
        sim = solve(net, cand.target_status, keep_script=dss_path)
        gates = [
            gate_g2_powerflow(sim, rules),
            gate_g2_ampacity(net, sim, rules),
            gate_g3_protection(net, rules),
            gate_g4_operation(net, status, cand.target_status),
        ]
        conclusion, note = aggregate(gates)
        result["candidates"].append({
            **cand.to_dict(),
            "conclusion": conclusion,
            "conclusion_note": note,
            "gates": gates,
            "sim": {
                "converged": sim["converged"],
                "loss_kw": sim["loss_kw"],
                "bus_voltage_pu": sim["bus_voltage_pu"],
                "branch_current_a": {k: round(v["max_a"], 1) for k, v in sim["branch_current_a"].items()},
            },
        })

    order = {"reviewable": 0, "conditional": 1, "rejected": 2}
    result["candidates"].sort(key=lambda c: (order.get(c["conclusion"], 9), -c["restored_load_kw"]))

    result["summary"] = {
        "candidate_count": len(result["candidates"]),
        "reviewable": sum(1 for c in result["candidates"] if c["conclusion"] == "reviewable"),
        "conditional": sum(1 for c in result["candidates"] if c["conclusion"] == "conditional"),
        "rejected": sum(1 for c in result["candidates"] if c["conclusion"] == "rejected"),
        "best": result["candidates"][0]["id"] if result["candidates"] else None,
        "restored_load_kw": result["candidates"][0]["restored_load_kw"] if result["candidates"] else 0.0,
        "elapsed_s": round(time.time() - started, 3),
        "conclusion": _overall(result),
    }

    _write(result, out, save_dss)
    return result


def _overall(result: dict) -> str:
    if not result["candidates"]:
        return "no_candidate"
    if any(c["conclusion"] == "reviewable" for c in result["candidates"]):
        return "has_reviewable"
    if any(c["conclusion"] == "conditional" for c in result["candidates"]):
        return "conditional_only"
    return "all_rejected"


def _write(result: dict, out, save_dss: bool) -> None:
    if out is None:
        return
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "report.md").write_text(render_markdown(result), encoding="utf-8")


def render_markdown(result: dict) -> str:
    s = result["summary"]
    lines = [
        "# 转供分析报告 · " + result["case"]["name"],
        "",
        "- 算例：" + result["case"]["path"],
        "- 引擎：" + str(result["engine"].get("name")) + " " + str(result["engine"].get("version", "")),
        "- 故障支路：" + str(result["fault"].get("branch", "未指定")),
        "- 结论：" + str(s.get("conclusion")) + "，共 " + str(s.get("candidate_count", 0)) + " 个候选"
        + "（可复核 %d / 条件 %d / 否决 %d）" % (s.get("reviewable", 0), s.get("conditional", 0), s.get("rejected", 0)),
        "",
        "## 失电范围",
        "",
        "失电母线：" + ("、".join(result["snapshot"]["dead_buses"]) or "无"),
        "",
        "## 候选",
        "",
        "| 候选 | 联络 | 恢复负荷 kW | 重要负荷 kW | 结论 | 说明 |",
        "|---|---|---|---|---|---|",
    ]
    for c in result["candidates"]:
        lines.append("| %s | %s | %.0f | %.0f | %s | %s |" % (
            c["id"], c["tie_id"], c["restored_load_kw"], c["restored_essential_kw"],
            c["conclusion"], c["conclusion_note"]))
    for c in result["candidates"]:
        lines += ["", "### " + c["id"] + "（联络 " + c["tie_id"] + "）", ""]
        for g in c["gates"]:
            lines.append("- **%s %s**：%s" % (g["gate"], g["name"], g["verdict"]))
            for r in g.get("reasons", []):
                lines.append("  - " + r["detail"])
        sim = c["sim"]
        if sim["bus_voltage_pu"]:
            vmin = min(v["min_pu"] for v in sim["bus_voltage_pu"].values())
            lines.append("- 最低电压：%.4f pu" % vmin)
    if result["gates"]:
        lines += ["", "## 断面门禁", ""]
        for g in result["gates"]:
            lines.append("- **%s %s**：%s" % (g["gate"], g["name"], g["verdict"]))
            for r in g.get("reasons", []):
                lines.append("  - " + r["detail"])
    lines += ["", "> 本报告为研究/辅助分析结果，不构成现场操作票；现场动作须经既有授权流程。", ""]
    return "\n".join(lines)
