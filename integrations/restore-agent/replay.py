"""Read frozen network states and their verified electrical evidence for replay."""
from __future__ import annotations

from collections import defaultdict, deque
from hashlib import sha256
from pathlib import Path

import pyarrow.parquet as pq

from contract import read_bundle
from engines import topology
import workflow

LABELS = {"parent": "故障后冻结断面", "after_wait": "隔离后等待结束", "after_transfer": "转供后"}
KINDS = {"bus": {"voltage_min", "voltage_max"}, "branch": {"thermal"},
         "source": {"source_p", "source_q", "source_capacity"}}


def _frozen(run_root: Path, run_id: str, candidate_id: str) -> tuple:
    result = workflow.load_result(run_root, run_id)
    folder = run_root / run_id
    bundle, _ = read_bundle(folder / "input")
    if bundle is None or bundle.fingerprint != result.get("fingerprint"):
        raise ValueError("归档中的冻结模型无法核验")
    candidates = result.get("candidates", [])
    candidate = next((row for row in candidates if row["id"] == candidate_id), None) if candidate_id else (
        candidates[0] if candidates else None)
    if candidate_id and candidate is None:
        raise ValueError("该运行没有此候选方案")
    return folder, bundle, result, candidate


def _checks(folder: Path, result: dict, filters: list, columns: list[str] | None = None) -> list[dict]:
    path = folder / "checks.parquet"
    if sha256(path.read_bytes()).hexdigest() != result["manifest"]["checks"]["sha256"]:
        raise ValueError("校核证据文件指纹不匹配")
    return pq.read_table(path, columns=columns, filters=filters).to_pylist()


def _coordinates(bundle) -> dict:
    """Use the frozen closed network as an iterative forest layout."""
    adjacency = defaultdict(list)
    nodes = [bus.id for bus in bundle.grid.buses]
    for branch in bundle.branches.values():
        if bundle.states[branch.id] and branch.id != bundle.fault.branch:
            adjacency[branch.from_bus].append(branch.to_bus)
            adjacency[branch.to_bus].append(branch.from_bus)
    roots = [source.bus for source in bundle.grid.sources if source.available] + nodes
    result = {}
    seen = set()
    next_row = 0
    for root in roots:
        if root in seen:
            continue
        seen.add(root)
        queue = deque([(root, 0)])
        visit = []
        children = defaultdict(list)
        while queue:
            current, depth = queue.popleft()
            visit.append((current, depth))
            for neighbor in adjacency[current]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    children[current].append(neighbor)
                    queue.append((neighbor, depth + 1))
        # Assign leaves in traversal order, then center parents over their children.
        leaves = []
        stack = [root]
        while stack:
            node = stack.pop()
            if children[node]:
                stack.extend(reversed(children[node]))
            else:
                leaves.append(node)
        ys = {node: next_row + index for index, node in enumerate(leaves)}
        for node, depth in reversed(visit):
            if children[node]:
                ys[node] = (ys[children[node][0]] + ys[children[node][-1]]) / 2
            result[node] = [36 + depth * 72, 35 + ys[node] * 32]
        next_row += len(leaves) + 1
    return result


def graph(run_root: Path, run_id: str, candidate_id: str = "") -> dict:
    folder, bundle, result, candidate = _frozen(run_root, run_id, candidate_id)
    base = bundle.states
    frames = [("parent", 0, base)]
    failed = defaultdict(set)
    if candidate is not None:
        if bundle.policy.wait_seconds > 0:
            frames.append(("after_wait", bundle.policy.wait_seconds, base))
        after = {**base, candidate["tie"]: True}
        frames.append(("after_transfer", candidate["completion_seconds"], after))
        filters = [("candidate_id", "=", candidate["id"]), ("verdict", "=", "fail")]
        for row in _checks(folder, result, filters, ["state_id", "object", "check"]):
            family = next((kind for kind, checks in KINDS.items() if row["check"] in checks), None)
            if family:
                failed[row["state_id"]].add((family, row["object"]))
    baseline, _ = topology(bundle, base)
    initial = {bus for bus, phases in baseline["phases"].items() if phases}
    phases = {bus.id: bus.phases for bus in bundle.grid.buses}
    labels = {"parent": "故障后断面（隔离未通过）"} if result["status"] == "isolation_blocked" else {}
    snapshots = []
    for state_id, seconds, switches in frames:
        net, _ = topology(bundle, switches)
        energized = {bus for bus, phases in net["phases"].items() if phases}
        snapshots.append({"id": state_id, "label": labels.get(state_id, LABELS[state_id]), "seconds": seconds,
                          "energized": sorted(energized), "restored": sorted(energized - initial),
                          "closed": [key for key, closed in switches.items() if closed],
                          "served": list(net["served"]), "failed": sorted(failed[state_id])})
    coordinates = _coordinates(bundle)
    return {"case": result["case"], "run": run_id, "candidate": candidate["id"] if candidate else "",
            "candidates": [{"id": row["id"], "tie": row["tie"], "status": row["status"]}
                           for row in result.get("candidates", [])],
            "fault": bundle.fault.branch, "forbidden": bundle.fault.forbidden_buses,
            "buses": [{"id": key, "phases": phases[key], "x": xy[0], "y": xy[1]} for key, xy in coordinates.items()],
            "branches": [{"id": row.id, "from": row.from_bus, "to": row.to_bus, "phases": row.phases,
                          "ampacity_a": row.ampacity_a} for row in bundle.branches.values()],
            "sources": [{"id": source.id, "bus": source.bus, "available": source.available}
                        for source in bundle.grid.sources],
            "loads": [{"id": load.id, "bus": load.bus, "kw": load.p_kw, "phases": load.phases}
                      for load in bundle.grid.loads], "states": snapshots}


def device_evidence(run_root: Path, run_id: str, candidate_id: str, state: str, device: str, kind: str) -> list[dict]:
    if state not in LABELS or kind not in KINDS:
        raise ValueError("回放状态或设备类型无效")
    folder, _, result, candidate = _frozen(run_root, run_id, candidate_id)
    if candidate is None:
        return []
    filters = [("candidate_id", "=", candidate["id"]), ("state_id", "=", state), ("object", "=", device),
               ("check", "in", list(KINDS[kind]))]
    return _checks(folder, result, filters)
