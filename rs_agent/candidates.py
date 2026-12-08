# -*- coding: utf-8 -*-
"""联络转供候选搜索。

首期口径（与设计文档一致）：
* 候选 = 一条当前断开的联络支路闭合后的目标拓扑；
* 必须通过：故障隔离门禁、辐射状校验（不得成环）；
* 排序：重要负荷恢复量 > 总恢复量 > 操作次数；
* 容量与电压由 OpenDSS 复核，不在本模块下结论。
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from .model import Network
from .topology import (
    energized_buses,
    has_cycle,
    isolation_check,
    source_buses,
)


@dataclass
class Candidate:
    id: str
    tie_id: str
    target_status: dict[str, bool]
    restored_buses: list[str]
    restored_load_kw: float
    restored_essential_kw: float
    restored_loads: list[str]
    op_count: int
    est_tie_a: float
    screens: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "tie_id": self.tie_id,
            "restored_buses": self.restored_buses,
            "restored_load_kw": round(self.restored_load_kw, 2),
            "restored_essential_kw": round(self.restored_essential_kw, 2),
            "restored_loads": self.restored_loads,
            "op_count": self.op_count,
            "est_tie_a": round(self.est_tie_a, 1),
            "screens": self.screens,
        }


def _sources_in_component(net: Network, status: dict[str, bool], bus: str) -> int:
    from .topology import reachable

    comp = reachable(net, status, [bus])
    return sum(1 for s in net.sources.values() if s.bus in comp)


def search_transfers(
    net: Network, status: dict[str, bool], fault: dict, rules: dict
) -> list[Candidate]:
    """枚举单联络转供候选；返回通过拓扑筛选的候选（未做电气校核）。"""
    live = energized_buses(net, status)
    dead = [b for b in net.buses if b not in live]
    dead_set = set(dead)
    out: list[Candidate] = []

    base_g1 = isolation_check(net, status, fault)
    if base_g1["verdict"] != "pass":
        return []

    for tie in net.ties():
        if status.get(tie.id, False):
            continue
        target = dict(status)
        target[tie.id] = True

        screens: list[dict] = []
        cyclic, ring = has_cycle(net, target)
        if cyclic:
            screens.append({"code": "LOOP", "detail": f"闭合 {tie.id} 后成环：{ring}"})
            continue
        g1 = isolation_check(net, target, fault)
        if g1["verdict"] != "pass":
            screens.append({"code": "ISOLATION", "detail": "闭合后破坏故障隔离", "reasons": g1["reasons"]})
            continue
        new_live = energized_buses(net, target)
        restored = sorted(dead_set & new_live)
        if not restored:
            screens.append({"code": "NO_EFFECT", "detail": "闭合后没有恢复任何失电母线"})
            continue
        multi = _sources_in_component(net, target, tie.frm)
        if multi > 1 and not rules.get("allow_multi_source", False):
            screens.append({"code": "MULTI_SOURCE", "detail": f"闭合后同一片区存在 {multi} 个电源，等同并列"})
            continue

        loads = [l for l in net.loads.values() if l.bus in restored]
        p = sum(l.p_kw for l in loads)
        ess = sum(l.p_kw for l in loads if l.essential)
        pf = 0.95
        if p > 0:
            q = sum(l.q_kvar for l in loads)
            s = math.hypot(p, q)
            pf = p / s if s else 1.0
        est_a = p / (math.sqrt(3) * net.base_kv * pf) if p > 0 else 0.0

        out.append(
            Candidate(
                id="C" + str(len(out) + 1),
                tie_id=tie.id,
                target_status=target,
                restored_buses=restored,
                restored_load_kw=p,
                restored_essential_kw=ess,
                restored_loads=[l.id for l in loads],
                op_count=1,
                est_tie_a=est_a,
                screens=screens,
            )
        )

    out.sort(key=lambda c: (-c.restored_essential_kw, -c.restored_load_kw, c.op_count, c.id))
    for i, c in enumerate(out, 1):
        c.id = "C%d" % i
    return out[: int(rules.get("max_candidates", 12))]
