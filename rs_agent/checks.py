# -*- coding: utf-8 -*-
"""分层校核与门禁（G1 隔离 / G2 潮流 / G3 保护 / G4 操作）。

判定取值：pass | violation | not_evaluated | not_applicable
与设计文档 V1.2 一致：缺必需证据时只能给「条件候选」，不得标为通过。
"""
from __future__ import annotations

from typing import Any

from .model import Network


def gate_g2_powerflow(sim: dict, rules: dict) -> dict:
    vmin = float(rules.get("v_min_pu", 0.93))
    vmax = float(rules.get("v_max_pu", 1.07))

    if not sim.get("converged"):
        return {
            "gate": "G2",
            "name": "三相潮流",
            "verdict": "not_evaluated",
            "reasons": [{"code": "NOT_CONVERGED", "detail": "潮流未收敛，电气量不可用"}],
        }

    reasons: list[dict] = []
    worst_v = {"bus": None, "pu": None}

    for bus, v in sim.get("bus_voltage_pu", {}).items():
        if worst_v["pu"] is None or v["min_pu"] < worst_v["pu"]:
            worst_v = {"bus": bus, "pu": round(v["min_pu"], 4)}
        if v["min_pu"] < vmin - 1e-9:
            reasons.append({
                "code": "UNDER_VOLTAGE", "bus": bus,
                "detail": "%s 最低相电压 %.4f pu < %.2f pu" % (bus, v["min_pu"], vmin),
            })
        if v["max_pu"] > vmax + 1e-9:
            reasons.append({
                "code": "OVER_VOLTAGE", "bus": bus,
                "detail": "%s 最高相电压 %.4f pu > %.2f pu" % (bus, v["max_pu"], vmax),
            })

    return {
        "gate": "G2",
        "name": "三相潮流",
        "verdict": "pass" if not reasons else "violation",
        "reasons": reasons,
        "worst_voltage": worst_v,
        "loss_kw": sim.get("loss_kw"),
        "limits": {"v_min_pu": vmin, "v_max_pu": vmax},
    }


def gate_g2_ampacity(net: Network, sim: dict, rules: dict) -> dict:
    factor = float(rules.get("ampacity_factor", 1.0))
    if not sim.get("converged"):
        return {"gate": "G2-amp", "name": "载流", "verdict": "not_evaluated", "reasons": []}
    reasons: list[dict] = []
    worst = {"branch": None, "ratio": None}
    for bid, cur in sim.get("branch_current_a", {}).items():
        br = net.branches.get(bid)
        if br is None:
            continue
        limit = br.amp_a * factor
        ratio = cur["max_a"] / limit if limit else 9e9
        if worst["ratio"] is None or ratio > worst["ratio"]:
            worst = {"branch": bid, "ratio": round(ratio, 3), "a": round(cur["max_a"], 1), "limit": limit}
        if ratio > 1.0 + 1e-9:
            reasons.append({
                "code": "OVER_CURRENT", "branch": bid,
                "detail": "%s 最大相电流 %.1f A > 限额 %.1f A" % (bid, cur["max_a"], limit),
            })
    return {
        "gate": "G2-amp",
        "name": "载流",
        "verdict": "pass" if not reasons else "violation",
        "reasons": reasons,
        "worst": worst,
    }


def gate_g3_protection(net: Network, rules: dict) -> dict:
    """保护适用性。

    本版没有定值组、方向元件与短路电流数据，因此**不假装校核过**：
    规则里没有保护包络时，明确返回 not_evaluated，候选只能算条件候选。
    """
    has_protection = bool(rules.get("protection_profiles"))
    if not has_protection:
        return {
            "gate": "G3",
            "name": "保护适用性",
            "verdict": "not_evaluated",
            "reasons": [{
                "code": "NO_PROTECTION_DATA",
                "detail": "算例未提供定值组/方向元件/短路参数，保护选择性未校核",
            }],
        }
    return {"gate": "G3", "name": "保护适用性", "verdict": "not_evaluated", "reasons": []}


def gate_g4_operation(
    net: Network, status: dict[str, bool], target: dict[str, bool]
) -> dict:
    """操作可行性：闭合项必须使网络保持辐射状（先断后合）。"""
    from .topology import has_cycle

    opens = [b for b in status if status[b] and not target.get(b, False)]
    closes = [b for b in target if target[b] and not status.get(b, False)]

    work = dict(status)
    for b in opens:
        work[b] = False
    reasons: list[dict] = []
    for b in closes:
        work[b] = True
        cyclic, ring = has_cycle(net, work)
        if cyclic:
            reasons.append({"code": "CLOSE_CAUSES_LOOP", "detail": "闭合 %s 时成环：%s" % (b, ring)})
            break
    return {
        "gate": "G4",
        "name": "操作可行性（先断后合）",
        "verdict": "pass" if not reasons else "violation",
        "reasons": reasons,
        "open_actions": opens,
        "close_actions": closes,
    }


def aggregate(gates: list[dict]) -> tuple[str, str]:
    """汇总门禁结果 → (结论, 说明)。"""
    verdicts = [g["verdict"] for g in gates]
    if "violation" in verdicts:
        return "rejected", "存在硬约束违反"
    if "not_evaluated" in verdicts:
        return "conditional", "存在未判定项，只能作为条件候选"
    return "reviewable", "适用的必需校核全部通过"
