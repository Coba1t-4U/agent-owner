"""Single-tie radial screening, candidate selection, and unbalanced AC evidence."""
from __future__ import annotations

from collections import defaultdict, deque
from math import hypot, isfinite, sqrt
from time import monotonic

import core
from contract import Bundle, issue


def topology(bundle: Bundle, states: dict[str, bool]) -> tuple[dict, list[dict]]:
    branches = bundle.branches
    graph = {bus.id: [] for bus in bundle.grid.buses}
    for branch in branches.values():
        if states[branch.id]:
            graph[branch.from_bus].append((branch.to_bus, branch))
            graph[branch.to_bus].append((branch.from_bus, branch))
    net = {"buses": graph, "branches": {
        item.id: {"from": item.from_bus, "to": item.to_bus} for item in branches.values()}}
    issues = []
    if any(states[key] for key in {bundle.fault.branch, *bundle.fault.must_open}):
        issues.append(issue("isolation_switch_closed", "fault.must_open", "故障或必断支路仍处闭合"))
    if core.has_cycle(net, states)[0]:
        issues.append(issue("cycle", "snapshot.branches", "闭合网络存在环路，当前规则只支持径向"))
    owners, paths, phases = {}, {}, {}
    for source in bundle.grid.sources:
        if not source.available:
            continue
        if source.bus in owners:
            issues.append(issue("multiple_sources", source.bus, "同一闭合分量有多个参考电源"))
            continue
        owners[source.bus] = source.id
        paths[source.bus] = ()
        phases[source.bus] = set(source.phases)
        queue = deque([source.bus])
        while queue:
            current = queue.popleft()
            for neighbor, branch in graph[current]:
                if neighbor in owners:
                    continue
                owners[neighbor] = source.id
                paths[neighbor] = (*paths[current], branch.id)
                phases[neighbor] = phases[current] & set(branch.phases)
                queue.append(neighbor)
    for bus in set(bundle.fault.forbidden_buses) & owners.keys():
        issues.append(issue("forbidden_energized", bus, "禁送区存在可达电源"))
    if bundle.fault.branch in branches and not states[bundle.fault.branch]:
        fault = branches[bundle.fault.branch]
        if fault.to_bus in core.reachable(net, states, [fault.from_bus]):
            issues.append(issue("backfeed_path", fault.id, "故障支路两端经其他闭合路径连通"))
    served = {}
    for load in bundle.grid.loads:
        phase_path = phases.get(load.bus, set())
        live = set(load.phases) & phase_path
        if live == set(load.phases):
            served[load.id] = owners[load.bus]
        elif live:
            issues.append(issue("partial_phase", load.id, "仅部分相别可送电，存在未建模的负荷状态"))
    return {"owners": owners, "phases": phases, "paths": paths, "served": served}, issues


def evidence(check: str, obj: str, value: float | None, limit: float | None, unit: str,
             *, minimum=False, phase: int | None = None, terminal: int | None = None) -> dict:
    margin = None if value is None or not isfinite(value) or limit is None else (
        value - limit if minimum else limit - value)
    return {"check": check, "object": obj, "phase": phase, "terminal": terminal,
            "value": value if value is not None and isfinite(value) else None, "limit": limit, "unit": unit,
            "margin": margin, "verdict": "pending" if margin is None else "pass" if margin >= -1e-7 else "fail"}


def source_evidence(bundle: Bundle, totals: dict[str, tuple[float, float]]) -> list[dict]:
    rows, apparent = [], {}
    for source in bundle.grid.sources:
        if not source.available:
            continue
        p, q = totals[source.id]
        apparent[source.id] = hypot(p, q)
        rows.extend([
            evidence("source_p", source.id, abs(p), source.p_limit_kw, "kW"),
            evidence("source_q", source.id, abs(q), source.q_limit_kvar, "kvar"),
            evidence("source_capacity", source.id, apparent[source.id], source.available_kva - source.reserve_kva, "kVA")])
    for group in bundle.policy.shared_limits:
        rows.append(evidence("shared_capacity", group.id,
                             sum(apparent.get(key, 0.0) for key in group.source_ids), group.available_kva, "kVA"))
    return rows


def screening(bundle: Bundle, network: dict, newly_live: set[str]) -> list[dict]:
    flows = defaultdict(lambda: [0.0, 0.0])
    totals = defaultdict(lambda: [0.0, 0.0])
    for load in bundle.grid.loads:
        source = network["served"].get(load.id)
        if source is None:
            continue
        factor = load.clpu_factor if load.id in newly_live else 1.0
        for index, power in enumerate((load.p_kw * factor, load.q_kvar * factor)):
            totals[source][index] += power
            for branch in network["paths"][load.bus]:
                for phase in load.phases:
                    flows[branch, phase][index] += power / len(load.phases)
    rows = source_evidence(bundle, totals)
    branches = bundle.branches
    kv_ln = bundle.grid.base_kv_ll / sqrt(3)
    rows.extend(evidence("estimated_current", branch, hypot(*power) / kv_ln, branches[branch].ampacity_a, "A", phase=phase)
                for (branch, phase), power in sorted(flows.items()))
    return rows


def enumerate_candidates(bundle: Bundle, baseline: dict) -> tuple[list[dict], list[dict]]:
    target = set(bundle.task.target_load_ids) or {load.id for load in bundle.grid.loads}
    accepted, excluded = [], []
    for tie in sorted(bundle.grid.ties, key=lambda value: value.id):
        if tie.id not in bundle.policy.allowed_ties:
            continue
        if bundle.states[tie.id] or not tie.operable or tie.switch_type == "non_load_break":
            excluded.append({"tie": tie.id, "reason": "非已确认常开或不具备动作资格"})
            continue
        completion = bundle.policy.wait_seconds + tie.close_seconds
        if completion > bundle.horizon_seconds:
            excluded.append({"tie": tie.id, "reason": "预计动作完成时间超出研究窗"})
            continue
        state = {**bundle.states, tie.id: True}
        after, issues = topology(bundle, state)
        if issues:
            excluded.append({"tie": tie.id, "reason": "拓扑或隔离门禁失败", "issues": issues})
            continue
        lost = baseline["served"].keys() - after["served"].keys()
        restored = after["served"].keys() - baseline["served"].keys()
        if lost or not (restored & target):
            excluded.append({"tie": tie.id, "reason": "会减少已供负荷或没有恢复目标负荷"})
            continue
        estimates = screening(bundle, after, restored)
        if not all(row["verdict"] == "pass" for row in estimates):
            excluded.append({"tie": tie.id, "reason": "容量或路径初筛越限",
                             "evidence": [row for row in estimates if row["verdict"] != "pass"]})
            continue
        loads = [item for item in bundle.grid.loads if item.id in restored & target]
        accepted.append({"tie": tie.id, "restored_load_ids": sorted(restored),
                         "restored_kw": sum(item.p_kw for item in loads),
                         "essential_kw": sum(item.p_kw for item in loads if item.essential),
                         "completion_seconds": completion, "screening": estimates,
                         "after": after, "states": state})
    return accepted, excluded


def rank_candidates(candidates: list[dict], budget_s: float, count: int) -> tuple[list[dict], str]:
    if not candidates:
        return [], "no_feasible_candidate_in_screened_scope"
    import pyomo.environ as pyo
    from pyomo.contrib.appsi.base import TerminationCondition
    from pyomo.contrib.appsi.solvers import Highs

    deadline = monotonic() + budget_s
    chosen = []
    remaining = list(enumerate(candidates))
    status = "optimal_in_enumerated_scope"
    while remaining and len(chosen) < count:
        model = pyo.ConcreteModel()
        model.x = pyo.Var([idx for idx, _ in remaining], domain=pyo.Binary)
        model.choose = pyo.Constraint(expr=sum(model.x.values()) == 1)
        model.locks = pyo.ConstraintList()
        solver = Highs()
        solver.config.load_solution = False
        best = None
        for field, sign in (("essential_kw", 1), ("restored_kw", 1), ("completion_seconds", -1)):
            left = deadline - monotonic()
            if left <= 0:
                status = "time_limit"
                break
            solver.config.time_limit = left
            metric = sum(sign * row[field] * model.x[idx] for idx, row in remaining)
            model.objective = pyo.Objective(expr=metric, sense=pyo.maximize)
            answer = solver.solve(model)
            if answer.best_feasible_objective is None:
                status = answer.termination_condition.name
                break
            answer.solution_loader.load_vars()
            best = next(idx for idx, _ in remaining if pyo.value(model.x[idx]) > 0.5)
            if answer.termination_condition != TerminationCondition.optimal:
                status = answer.termination_condition.name
                break
            model.locks.add(metric >= pyo.value(metric) - 1e-7)
            model.del_component(model.objective)
        if best is not None:
            candidate = candidates[best]
            candidate["solver_status"] = status
            chosen.append(candidate)
            remaining = [(idx, row) for idx, row in remaining if idx != best]
        if status != "optimal_in_enumerated_scope":
            break
    return chosen, status


def phase_matrix(diagonal: float, mutual: float, size: int) -> str:
    return "[" + " | ".join(" ".join(str(mutual) for _ in range(row)) + (" " if row else "") +
                            str(diagonal) for row in range(size)) + "]"


def solve_ac(bundle: Bundle, network: dict, states: dict, newly_live: set[str]) -> tuple[str, list[dict]]:
    """Build an isolated single-voltage DSS circuit from validated numeric fields."""
    import opendssdirect

    dss = opendssdirect.dss.NewContext()
    dss.Basic.AllowChangeDir(False)
    kv = bundle.grid.base_kv_ll
    vs = [source for source in bundle.grid.sources if source.available]
    aliases = {bus.id: f"b{idx}" for idx, bus in enumerate(bundle.grid.buses)}

    def port(bus: str, phases: list[int]) -> str:
        return aliases[bus] + "." + ".".join(map(str, phases))

    try:
        for idx, source in enumerate(vs):
            name = "circuit.restore" if idx == 0 else f"vsource.src{idx}"
            dss.Command(f"new {name} bus1={port(source.bus, [1, 2, 3])} basekv={kv} "
                        f"pu={source.voltage_pu} phases=3 r1={source.r1_ohm} x1={source.x1_ohm} "
                        f"r0={source.r0_ohm} x0={source.x0_ohm}")
        branches = list(bundle.branches.values())
        active = [(idx, row) for idx, row in enumerate(branches)
                  if states[row.id] and network["owners"].get(row.from_bus)]
        for idx, line in active:
            ph = sorted(line.phases)
            dss.Command(f"new line.l{idx} bus1={port(line.from_bus, ph)} bus2={port(line.to_bus, ph)} "
                        f"phases={len(ph)} length=1 units=none "
                        f"rmatrix={phase_matrix(line.r_ohm, line.mutual_r_ohm, len(ph))} "
                        f"xmatrix={phase_matrix(line.x_ohm, line.mutual_x_ohm, len(ph))} "
                        f"cmatrix={phase_matrix(0, 0, len(ph))} normamps={line.ampacity_a}")
        for idx, load in enumerate(bundle.grid.loads):
            if load.id not in network["served"]:
                continue
            factor = load.clpu_factor if load.id in newly_live else 1
            for phase in load.phases:
                dss.Command(f"new load.d{idx}p{phase} bus1={port(load.bus, [phase])}.0 phases=1 conn=wye "
                            f"kv={kv / sqrt(3)} kw={load.p_kw * factor / len(load.phases)} "
                            f"kvar={load.q_kvar * factor / len(load.phases)} model=1")
        dss.Command(f"set voltagebases=[{kv}]")
        dss.Command("calcvoltagebases")
        dss.Command("set controlmode=off")
        dss.Solution.Solve()
        if not dss.Solution.Converged():
            return "nonconverged", []
        rows = []
        for bus, phases in network["phases"].items():
            dss.Circuit.SetActiveBus(aliases[bus])
            volts = dict(zip(dss.Bus.Nodes(), dss.Bus.puVmagAngle()[::2], strict=True))
            for phase in sorted(phases):
                rows.extend([
                    evidence("voltage_min", bus, volts.get(phase), bundle.policy.v_min_pu, "pu", minimum=True, phase=phase),
                    evidence("voltage_max", bus, volts.get(phase), bundle.policy.v_max_pu, "pu", phase=phase)])
        for idx, line in active:
            dss.Circuit.SetActiveElement(f"line.l{idx}")
            conductors = dss.CktElement.NumConductors()
            for number, (phase, current) in enumerate(zip(dss.CktElement.NodeOrder(),
                                                          dss.CktElement.CurrentsMagAng()[::2], strict=True)):
                if phase in network["phases"].get(line.from_bus if number < conductors else line.to_bus, ()):
                    rows.append(evidence("thermal", line.id, current, line.ampacity_a, "A",
                                         phase=phase, terminal=1 + number // conductors))
        totals = {}
        for idx, source in enumerate(vs):
            dss.Circuit.SetActiveElement("vsource.source" if idx == 0 else f"vsource.src{idx}")
            flows = dss.CktElement.Powers()[:2 * dss.CktElement.NumConductors()]
            totals[source.id] = (-sum(flows[::2]), -sum(flows[1::2]))
        return "converged", rows + source_evidence(bundle, totals)
    except (RuntimeError, TypeError, ValueError, IndexError, KeyError) as error:
        return "engine_error:" + type(error).__name__, []
