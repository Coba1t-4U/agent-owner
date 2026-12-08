# -*- coding: utf-8 -*-
"""拓扑计算：连通性、带电范围、环路检测、故障隔离核查。

不使用 networkx：图规模小，BFS/并查集足够，且减少运行期依赖。
"""
from __future__ import annotations

from collections import deque
from typing import Iterable

from .model import Branch, Network


def adjacency(net: Network, status: dict[str, bool]) -> dict[str, list[Branch]]:
    adj: dict[str, list[Branch]] = {b: [] for b in net.buses}
    for br in net.branches.values():
        if status.get(br.id, False):
            adj[br.frm].append(br)
            adj[br.to].append(br)
    return adj


def reachable(net: Network, status: dict[str, bool], starts: Iterable[str]) -> set[str]:
    """从给定母线出发、沿闭合支路可达的母线集合。"""
    seen: set[str] = set()
    q: deque[str] = deque([s for s in starts if s in net.buses])
    seen.update(q)
    adj = adjacency(net, status)
    while q:
        cur = q.popleft()
        for br in adj[cur]:
            nxt = net.other_end(br, cur)
            if nxt not in seen:
                seen.add(nxt)
                q.append(nxt)
    return seen


def source_buses(net: Network) -> list[str]:
    return [s.bus for s in net.sources.values()]


def energized_buses(net: Network, status: dict[str, bool]) -> set[str]:
    return reachable(net, status, source_buses(net))


def components(net: Network, status: dict[str, bool]) -> list[set[str]]:
    seen: set[str] = set()
    out: list[set[str]] = []
    for bus in net.buses:
        if bus in seen:
            continue
        comp = reachable(net, status, [bus])
        seen |= comp
        out.append(comp)
    return out


def find_path(
    net: Network, status: dict[str, bool], a: str, b: str, skip: str | None = None
) -> list[str] | None:
    """返回 a→b 的支路序列（最短），skip 指定排除的支路。"""
    if a == b:
        return []
    prev: dict[str, tuple[str, str]] = {}
    seen = {a}
    q: deque[str] = deque([a])
    adj = adjacency(net, status)
    while q:
        cur = q.popleft()
        for br in adj[cur]:
            if skip and br.id == skip:
                continue
            nxt = net.other_end(br, cur)
            if nxt in seen:
                continue
            seen.add(nxt)
            prev[nxt] = (cur, br.id)
            if nxt == b:
                path: list[str] = []
                node = b
                while node != a:
                    p, eid = prev[node]
                    path.append(eid)
                    node = p
                return list(reversed(path))
            q.append(nxt)
    return None


def has_cycle(net: Network, status: dict[str, bool]) -> tuple[bool, list[str] | None]:
    """闭合支路是否成环；返回 (是否成环, 一条环上的支路)。"""
    parent: dict[str, str] = {b: b for b in net.buses}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for br in net.branches.values():
        if not status.get(br.id, False):
            continue
        ra, rb = find(br.frm), find(br.to)
        if ra == rb:
            return True, [br.id]
        parent[ra] = rb
    return False, None


def isolation_check(
    net: Network, status: dict[str, bool], fault: dict
) -> dict:
    """故障隔离门禁（G1）。

    判定三件事：
      1. 故障支路必须断开；
      2. 故障支路两端不能被其它闭合路径重新接通（反送）；
      3. 必须保持断开的支路（isolation / must_open）不得闭合。
    """
    fault_branch = fault.get("branch")
    must_open = list(fault.get("must_open", []) or [])
    reasons: list[dict] = []

    if fault_branch:
        if fault_branch not in net.branches:
            reasons.append({"code": "FAULT_BRANCH_UNKNOWN", "detail": f"故障支路 {fault_branch} 不在算例中"})
        elif status.get(fault_branch, False):
            reasons.append({"code": "FAULT_BRANCH_CLOSED", "detail": f"故障支路 {fault_branch} 仍处闭合状态"})
        else:
            br = net.branches[fault_branch]
            alt = find_path(net, status, br.frm, br.to, skip=fault_branch)
            if alt:
                reasons.append(
                    {"code": "FAULT_BACKFEED_PATH", "detail": f"故障支路两端仍经 {'→'.join(alt)} 连通，存在反送电风险"}
                )

    for bid in must_open:
        if bid in net.branches and status.get(bid, False):
            reasons.append({"code": "MUST_OPEN_CLOSED", "detail": f"规定断开的支路 {bid} 处于闭合状态"})

    return {
        "gate": "G1",
        "name": "故障隔离",
        "verdict": "pass" if not reasons else "violation",
        "reasons": reasons,
        "fault_branch": fault_branch,
    }


def radial_check(net: Network, status: dict[str, bool]) -> dict:
    """辐射状校验（G4 的一部分）：闭合支路不得成环。"""
    cyclic, ring = has_cycle(net, status)
    return {
        "gate": "G4-radial",
        "name": "辐射状（无环）",
        "verdict": "violation" if cyclic else "pass",
        "reasons": [] if not cyclic else [{"code": "LOOP_DETECTED", "detail": f"闭合后成环，涉及支路 {ring}"}],
    }
