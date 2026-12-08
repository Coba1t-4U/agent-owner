# -*- coding: utf-8 -*-
"""恢复分析核心：断面、隔离门禁、联络候选（不含潮流）。"""
from __future__ import annotations

import json
import math
from collections import deque
from pathlib import Path


def load_case(case_dir):
    d = Path(case_dir)
    raw = json.loads((d / "case.json").read_text(encoding="utf-8"))
    snap = json.loads((d / "snapshot.json").read_text(encoding="utf-8")) if (d/"snapshot.json").is_file() else {}
    fault = json.loads((d / "fault.json").read_text(encoding="utf-8")) if (d/"fault.json").is_file() else {}
    rules = json.loads((d / "rules.json").read_text(encoding="utf-8")) if (d/"rules.json").is_file() else {}
    branches = {}
    for b in raw.get("lines", []):
        branches[b["id"]] = dict(b, kind="line")
    for b in raw.get("ties", []):
        branches[b["id"]] = dict(b, kind="tie")
    status = {}
    for bid, b in branches.items():
        status[bid] = bool(snap.get("branches", {}).get(bid, b["kind"] == "line"))
    rules.setdefault("v_min_pu", 0.93)
    rules.setdefault("v_max_pu", 1.07)
    return {
        "name": raw.get("name", d.name),
        "base_kv": float(raw.get("base_kv", 10.0)),
        "buses": {x["id"]: x for x in raw.get("buses", [])},
        "branches": branches,
        "loads": {x["id"]: x for x in raw.get("loads", [])},
        "sources": {x["id"]: x for x in raw.get("sources", [])},
    }, status, fault, rules


def _adj(net, status):
    adj = {b: [] for b in net["buses"]}
    for bid, br in net["branches"].items():
        if status.get(bid):
            adj[br["from"]].append((br["to"], bid))
            adj[br["to"]].append((br["from"], bid))
    return adj


def reachable(net, status, starts):
    adj = _adj(net, status)
    seen = set(s for s in starts if s in net["buses"])
    q = deque(seen)
    while q:
        cur = q.popleft()
        for nxt, _ in adj[cur]:
            if nxt not in seen:
                seen.add(nxt)
                q.append(nxt)
    return seen


def has_cycle(net, status):
    parent = {b: b for b in net["buses"]}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for bid, br in net["branches"].items():
        if not status.get(bid):
            continue
        ra, rb = find(br["from"]), find(br["to"])
        if ra == rb:
            return True, bid
        parent[ra] = rb
    return False, None


def isolation(net, status, fault):
    reasons = []
    fb = fault.get("branch")
    if fb and fb in net["branches"]:
        if status.get(fb):
            reasons.append("故障支路 %s 仍闭合" % fb)
        else:
            # 检查两端是否还有其它闭合通路（反送）
            br = net["branches"][fb]
            st = dict(status); st[fb] = False
            alt = br["to"] in reachable(net, st, [br["from"]])
            if alt:
                reasons.append("故障支路两端仍经其它路径连通，存在反送风险")
    for bid in fault.get("must_open", []) or []:
        if status.get(bid):
            reasons.append("规定断开的支路 %s 处于闭合状态" % bid)
    return {"verdict": "pass" if not reasons else "violation", "reasons": reasons}


def candidates(net, status, fault, rules):
    live = reachable(net, status, [s["bus"] for s in net["sources"].values()])
    dead = set(net["buses"]) - live
    base_g1 = isolation(net, status, fault)
    if base_g1["verdict"] != "pass":
        return [], base_g1
    out = []
    for bid, br in net["branches"].items():
        if br["kind"] != "tie" or status.get(bid):
            continue
        target = dict(status); target[bid] = True
        cyc, ring = has_cycle(net, target)
        if cyc:
            continue
        if isolation(net, target, fault)["verdict"] != "pass":
            continue
        new_live = reachable(net, target, [s["bus"] for s in net["sources"].values()])
        restored = sorted(dead & new_live)
        if not restored:
            continue
        loads = [l for l in net["loads"].values() if l["bus"] in restored]
        p = sum(float(l.get("p_kw", 0)) for l in loads)
        q = sum(float(l.get("q_kvar", 0)) for l in loads)
        s = math.hypot(p, q) or p or 1
        est_a = p / (math.sqrt(3) * net["base_kv"] * (p / s)) if p else 0
        out.append({
            "id": "C%d" % (len(out) + 1),
            "tie": bid,
            "restored_buses": restored,
            "restored_kw": round(p, 1),
            "essential_kw": round(sum(float(l.get("p_kw", 0)) for l in loads if l.get("essential")), 1),
            "est_tie_a": round(est_a, 1),
            "tie_ampacity_a": br.get("ampacity_a"),
        })
    out.sort(key=lambda c: (-c["essential_kw"], -c["restored_kw"]))
    for i, c in enumerate(out, 1):
        c["id"] = "C%d" % i
    return out, base_g1


def analyze(case_dir):
    net, status, fault, rules = load_case(case_dir)
    live = reachable(net, status, [s["bus"] for s in net["sources"].values()])
    dead = sorted(set(net["buses"]) - live)
    g1 = isolation(net, status, fault)
    cands, _ = candidates(net, status, fault, rules)
    for c in cands:
        cap = c.get("tie_ampacity_a")
        if cap and c["est_tie_a"] > cap:
            c["screening"] = "rejected: 估算电流 %.1f A > 载流限额 %s A" % (c["est_tie_a"], cap)
        else:
            c["screening"] = "pass（仅拓扑与容量粗筛，三相潮流未算）"
    return {
        "case": net["name"],
        "base_kv": net["base_kv"],
        "fault": fault.get("branch"),
        "dead_buses": dead,
        "isolation": g1,
        "candidates": cands,
        "note": "本版只做拓扑与容量粗筛，OpenDSS 三相校核尚未接入",
    }
