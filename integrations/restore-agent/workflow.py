"""Restoration milestones, evidence, immutable runs, and read-only queries."""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
import re
import shutil
from tempfile import mkdtemp
from time import monotonic
from uuid import uuid4

from contract import Bundle, STATIC_CHECKS, issue, read_bundle
import engines

VERSION = "restore-desktop/1.3.0"
SCOPE = "离线单断面、已隔离故障、同电压级径向配网、每次一处联络"
STAGES = (
    ("task", "任务与目标"), ("freeze", "网架与断面预检并冻结"),
    ("isolation", "故障隔离与禁送区核对"), ("plan", "支持路径初筛与候选优化"),
    ("simulate", "动作编译、逐状态三相校核与越限补选"), ("review", "专业复核与证据归档"),
    ("feedback", "观测反馈与重算"),
)
TABLES = ("candidates", "actions", "checks", "load_service")
REQUIRED_PACKAGES = ("pyomo", "highspy", "OpenDSSDirect.py", "dss-python", "dss-python-backend", "pyarrow", "duckdb", "pydantic")
RUN_ID = re.compile(r"[0-9a-f]{24}\Z")


def workflow_description() -> dict:
    return {"version": VERSION, "mode": "post_fault_transfer", "scope": SCOPE,
            "stages": [{"id": key, "name": name} for key, name in STAGES],
            "data_files": ["task.json", "case.json", "snapshot.json", "fault.json", "rules.json"],
            "source": "新型配电系统恢复智能体设计文档 V1.2，第1、3–9、11章",
            "boundary": "离线决策辅助，专业复核待办；现场状态和操作由现有授权流程确认"}


def engine_versions() -> dict:
    output = {}
    for name in REQUIRED_PACKAGES:
        try:
            output[name] = version(name)
        except PackageNotFoundError:
            output[name] = None
    return output


def validated(case: Path) -> tuple[Bundle | None, dict, dict | None]:
    bundle, problems = read_bundle(case)
    result = {"case": case.name, "workflow_version": VERSION, "study_scope": SCOPE,
              "stages": {key: "waiting" for key, _ in STAGES},
              "issues": problems, "status": "precheck_blocked", "candidates": [], "fault": None,
              "dispatch_authorized": False}
    result["stages"]["task"] = "confirmed" if bundle is not None else "pending_data"
    if bundle is None or problems:
        result["stages"]["freeze"] = "blocked"
        return None, result, None
    result.update({"case": bundle.grid.name, "project_id": bundle.task.project_id, "snapshot_id": bundle.snapshot.snapshot_id,
                   "observed_at": bundle.snapshot.observed_at.isoformat(), "source_ref": bundle.snapshot.source_ref,
                   "policy_id": bundle.policy.policy_id, "fingerprint": bundle.fingerprint,
                   "fault": bundle.fault.branch, "horizon": bundle.task.horizon.model_dump(mode="json"),
                   "required_checks": list(dict.fromkeys([*STATIC_CHECKS, *bundle.task.required_checks]))})
    before, topology_issues = engines.topology(bundle, bundle.states)
    result["stages"]["freeze"] = "ready_to_freeze"
    result["issues"] = topology_issues
    if topology_issues:
        result["stages"]["isolation"] = "blocked"
        result["status"] = "isolation_blocked"
        return bundle, result, None
    result["stages"]["isolation"] = "passed"
    result.update({"status": "ready", "dead_buses": sorted({bus.id for bus in bundle.grid.buses} - before["owners"].keys()),
                   "forbidden_buses": bundle.fault.forbidden_buses,
                   "baseline_served_load_ids": sorted(before["served"]),
                   "electrical_check": "not_run"})
    return bundle, result, before


def validation_result(case: Path) -> dict:
    return validated(case)[1]


def make_candidate(bundle: Bundle, before: dict, baseline_ac: tuple[str, list[dict]],
                   candidate: dict, candidate_id: str) -> tuple[dict, list[dict], list[dict], list[dict]]:
    restored = set(candidate["restored_load_ids"])
    after_status, after_rows = engines.solve_ac(bundle, candidate["after"], candidate["states"], restored)
    baseline_status, baseline_rows = baseline_ac
    states = [("parent", 0.0, baseline_status, baseline_rows)]
    actions = []
    wait_seconds = bundle.policy.wait_seconds
    if wait_seconds > 0:
        actions.append({"action_id": "wait", "when_s": wait_seconds, "before_state": "parent",
                        "after_state": "after_wait", "target_id": None, "action_type": "wait"})
        states.append(("after_wait", wait_seconds, baseline_status, baseline_rows))
    actions.append({"action_id": "simulate_close", "when_s": candidate["completion_seconds"],
                    "before_state": "after_wait" if wait_seconds > 0 else "parent", "after_state": "after_transfer",
                    "target_id": candidate["tie"], "action_type": "offline_close"})
    states.append(("after_transfer", candidate["completion_seconds"], after_status, after_rows))
    rows = []
    for label, offset, solver_status, state_rows in states:
        rows.extend(dict(item, state_id=label, time_s=offset, engine="OpenDSSDirect.py", candidate_id=candidate_id)
                    for item in state_rows)
        if solver_status != "converged":
            rows.append(dict(engines.evidence("convergence", solver_status, None, None, ""),
                             state_id=label, time_s=offset, engine="OpenDSSDirect.py", candidate_id=candidate_id))
    for check in bundle.task.required_checks:
        if check not in STATIC_CHECKS:
            rows.append(dict(engines.evidence(check, "专项证据未接入", None, None, ""),
                             state_id="after_transfer", time_s=candidate["completion_seconds"],
                             engine="专业专项", candidate_id=candidate_id))
    for offset, row in enumerate(rows, 1):
        row["evidence_ref"] = f"{candidate_id}/check/{offset}"
        row["rule_ref"] = bundle.policy.policy_id
    verdicts = {row["verdict"] for row in rows}
    status = "rejected" if "fail" in verdicts else "pending_evidence" if "pending" in verdicts else "review_pending"
    supply = []
    for load in bundle.grid.loads:
        initial = load.id in before["served"]
        at_end = initial or load.id in restored
        off_seconds = 0.0 if initial else candidate["completion_seconds"] if at_end else bundle.horizon_seconds
        supply.append({"candidate_id": candidate_id, "load_id": load.id, "essential": load.essential,
                       "demand_kw": load.p_kw, "planned_served_kw": load.p_kw if at_end else 0.0,
                       "source_id": candidate["after"]["served"].get(load.id), "unserved_seconds": off_seconds,
                       "ens_mwh": load.p_kw * off_seconds / 3_600_000 if status == "review_pending" else None,
                       "unserved_reason": None if at_end else "禁送区" if load.bus in bundle.fault.forbidden_buses else "本候选不可达"})
    out = {"id": candidate_id, "tie": candidate["tie"], "restored_kw": candidate["restored_kw"],
           "essential_kw": candidate["essential_kw"], "restored_load_ids": candidate["restored_load_ids"],
           "completion_seconds": candidate["completion_seconds"], "status": status,
           "solver_status": candidate["solver_status"], "checked_states": sum(record[2] == "converged" for record in states),
           "required_states": len(states), "estimated_ens_mwh": sum(row["ens_mwh"] for row in supply)
           if status == "review_pending" else None, "action_count": 1,
           "first_exception": next((row for row in rows if row["verdict"] != "pass"), None)}
    return out, [dict(row, candidate_id=candidate_id) for row in actions], rows, supply


def publish(run_root: Path, bundle: Bundle, result: dict, tables: dict) -> dict:
    import pyarrow as pa
    import pyarrow.parquet as pq

    run_root.mkdir(parents=True, exist_ok=True)
    final = run_root / result["run_id"]
    if final.is_dir():
        current = json.loads((final / "result.json").read_text(encoding="utf-8"))
        return dict(current, reused=True)
    temp = Path(mkdtemp(prefix=".writing-", dir=run_root))
    schemas = {
        "candidates": [
            ("id", pa.string()), ("tie", pa.string()), ("status", pa.string()), ("solver_status", pa.string()),
            ("restored_kw", pa.float64()), ("essential_kw", pa.float64()), ("completion_seconds", pa.float64()),
            ("estimated_ens_mwh", pa.float64()), ("checked_states", pa.int64()), ("required_states", pa.int64())],
        "actions": [
            ("candidate_id", pa.string()), ("action_id", pa.string()), ("action_type", pa.string()),
            ("target_id", pa.string()), ("when_s", pa.float64()), ("before_state", pa.string()), ("after_state", pa.string())],
        "checks": [
            ("candidate_id", pa.string()), ("state_id", pa.string()), ("time_s", pa.float64()), ("object", pa.string()),
            ("phase", pa.int64()), ("terminal", pa.int64()), ("check", pa.string()), ("value", pa.float64()),
            ("limit", pa.float64()), ("margin", pa.float64()), ("unit", pa.string()), ("verdict", pa.string()),
            ("rule_ref", pa.string()), ("evidence_ref", pa.string()), ("engine", pa.string())],
        "load_service": [
            ("candidate_id", pa.string()), ("load_id", pa.string()), ("essential", pa.bool_()),
            ("demand_kw", pa.float64()), ("planned_served_kw", pa.float64()), ("source_id", pa.string()),
            ("unserved_seconds", pa.float64()), ("ens_mwh", pa.float64()), ("unserved_reason", pa.string())],
    }
    try:
        frozen = temp / "input"
        frozen.mkdir()
        for name, data in bundle.documents.items():
            (frozen / name).write_bytes(data)
        manifest = {}
        for name, schema in schemas.items():
            file = temp / f"{name}.parquet"
            table = pa.Table.from_pylist(tables[name], schema=pa.schema(schema))
            pq.write_table(table, file)
            if pq.ParquetFile(file).metadata.num_rows != table.num_rows:
                raise RuntimeError("证据表行数校验失败")
            manifest[name] = {"rows": table.num_rows, "sha256": sha256(file.read_bytes()).hexdigest()}
        result["manifest"] = manifest
        result["stages"]["freeze"] = "frozen"
        (temp / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
        try:
            temp.rename(final)
        except OSError:
            if final.is_dir() and (final / "result.json").is_file():
                current = json.loads((final / "result.json").read_text(encoding="utf-8"))
                return dict(current, reused=True)
            raise
        return result
    finally:
        if temp.exists():
            shutil.rmtree(temp)


def analyze(case: Path, run_root: Path, *, parent: dict | None = None) -> dict:
    bundle, result, before = validated(case)
    if bundle is None:
        return result
    if parent is not None:
        old_time = datetime.fromisoformat(parent["observed_at"])
        if (bundle.task.project_id != parent["project_id"] or bundle.snapshot.snapshot_id == parent["snapshot_id"]
                or bundle.snapshot.observed_at <= old_time):
            result["status"] = "feedback_blocked"
            result["issues"].append(issue("stale_feedback", "snapshot.json", "反馈必须属于同一项目并提供更新的观测断面"))
            return result
        result["previous_run_id"] = parent["run_id"]
        result["stages"]["feedback"] = "new_observation"
    versions = engine_versions()
    missing = [name for name, installed in versions.items() if installed is None]
    if missing:
        result["status"] = "engine_missing"
        result["issues"].append(issue("missing_dependency", "engine", "、".join(missing)))
        return result
    identity = json.dumps([VERSION, bundle.fingerprint, versions, result.get("previous_run_id")], sort_keys=True)
    result["run_id"] = sha256(identity.encode()).hexdigest()[:24]
    result["result_version"] = 1
    result["engine_versions"] = versions
    result["created_at"] = datetime.now(timezone.utc).isoformat()
    result["review_status"] = "not_ready"
    final = run_root / result["run_id"] / "result.json"
    if final.is_file():
        return dict(json.loads(final.read_text(encoding="utf-8")), reused=True)
    tables = {name: [] for name in TABLES}
    if before is not None:
        possibilities, excluded = engines.enumerate_candidates(bundle, before)
        result["screened_out"] = excluded
        limit = bundle.task.budgets.max_candidates
        remaining = possibilities.copy()
        deadline = monotonic() + bundle.task.budgets.solve_time_s
        baseline = None
        accepted = 0
        solver_status = "no_feasible_candidate_in_screened_scope"
        stop_reason = "candidate_pool_exhausted" if remaining else "no_screened_candidate"
        while remaining and accepted < limit:
            left = deadline - monotonic()
            if left <= 0:
                stop_reason = "time_limit"
                break
            try:
                ranked, solver_status = engines.rank_candidates(remaining, left, 1)
            except (RuntimeError, ValueError, AttributeError, ImportError):
                ranked, solver_status = [], "solver_error"
            if not ranked:
                stop_reason = solver_status
                break
            if monotonic() >= deadline:
                stop_reason = "time_limit"
                break
            if baseline is None:
                baseline = engines.solve_ac(bundle, before, bundle.states, set())
            candidate = ranked[0]
            remaining.remove(candidate)
            candidate_id = f"C{len(tables['candidates']) + 1}"
            summary, actions, checks, supply = make_candidate(bundle, before, baseline, candidate, candidate_id)
            tables["candidates"].append(summary)
            tables["actions"].extend(actions)
            tables["checks"].extend(checks)
            tables["load_service"].extend(supply)
            if summary["status"] == "review_pending":
                accepted += 1
            if solver_status != "optimal_in_enumerated_scope" and remaining and accepted < limit:
                stop_reason = solver_status
                break
        if accepted >= limit:
            stop_reason = "enough_verified_candidates"
        result["solver_status"] = solver_status
        result["stages"]["plan"] = solver_status
        result["candidates"] = tables["candidates"]
        result["candidate_search"] = {"requested": limit, "screened_in": len(possibilities),
                                      "checked": len(tables["candidates"]), "passed": accepted,
                                      "remaining": len(remaining), "stop_reason": stop_reason}
        if result["candidates"]:
            result["stages"]["simulate"] = "ran"
            result["status"] = "review_pending" if accepted else "checks_unresolved"
            if accepted:
                result["review_status"] = "pending_professional_review"
                result["stages"]["review"] = "awaiting_professional"
        else:
            result["status"] = "no_candidate" if stop_reason == "no_screened_candidate" else stop_reason
    return publish(run_root, bundle, result, tables)


def load_result(run_root: Path, run_id: str) -> dict:
    if not RUN_ID.fullmatch(run_id):
        raise ValueError("运行编号格式无效")
    file = run_root / run_id / "result.json"
    if not file.is_file():
        raise ValueError("未找到已归档的运行")
    return json.loads(file.read_text(encoding="utf-8"))


def reviews_for(run_root: Path, run_id: str) -> list[dict]:
    if not RUN_ID.fullmatch(run_id):
        return []
    folder = run_root / run_id / "reviews"
    rows = []
    for file in sorted(folder.glob("*.json")):
        try:
            rows.append(json.loads(file.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
    return sorted(rows, key=lambda item: item["recorded_at"])


def record_review(run_root: Path, request: dict) -> dict:
    """Record a local professional opinion without granting operating authority."""
    result = load_result(run_root, request["run_id"])
    candidate = next((row for row in result["candidates"] if row["id"] == request["candidate_id"]), None)
    if candidate is None or candidate["status"] != "review_pending":
        raise ValueError("该候选的必需校核证据尚不齐全")
    reviewer = request["reviewer"].strip()
    source = request["reference"].strip()
    opinion = request["opinion"].strip()
    if not (0 < len(reviewer) <= 80 and 0 < len(source) <= 160 and 0 < len(opinion) <= 1000):
        raise ValueError("请填写复核人、参考凭证和复核意见")
    if request["assessment"] not in {"accept_for_study", "needs_revision"}:
        raise ValueError("请选择复核意见类型")
    record = {"recorded_at": datetime.now(timezone.utc).isoformat(), "run_id": result["run_id"],
              "result_version": result["result_version"], "candidate_id": candidate["id"],
              "evidence_sha256": result["manifest"]["checks"]["sha256"], "reviewer": reviewer,
              "reference": source, "assessment": request["assessment"], "opinion": opinion,
              "dispatch_authorized": False}
    folder = run_root / result["run_id"] / "reviews"
    folder.mkdir(exist_ok=True)
    pending = folder / (uuid4().hex + ".tmp")
    pending.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    pending.rename(pending.with_suffix(".json"))
    return record


def query(run_root: Path, run_id: str, table: str, *, candidate: str | None = None,
          limit: int = 50, offset: int = 0) -> dict:
    result = load_result(run_root, run_id)
    if table == "summary":
        return dict(result, review_records=reviews_for(run_root, run_id))
    if table not in TABLES or not 1 <= limit <= 200 or offset < 0:
        raise ValueError("结果表或分页参数无效")
    file = run_root / run_id / f"{table}.parquet"
    if sha256(file.read_bytes()).hexdigest() != result["manifest"][table]["sha256"]:
        raise ValueError("证据文件指纹不匹配")
    import duckdb
    predicate = "" if candidate is None else (" WHERE id = ?" if table == "candidates" else " WHERE candidate_id = ?")
    params = [str(file)] if candidate is None else [str(file), candidate]
    with duckdb.connect(database=":memory:") as db:
        data = db.execute("SELECT * FROM read_parquet(?)" + predicate + " LIMIT ? OFFSET ?", [*params, limit, offset])
        fields = [column[0] for column in data.description]
        rows = [dict(zip(fields, record, strict=True)) for record in data.fetchall()]
    return {"run_id": run_id, "result_version": result["result_version"], "table": table, "limit": limit,
            "offset": offset, "rows": rows}
