"""Versioned inputs for the offline, post-fault single-tie study."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StrictBool, StringConstraints, ValidationError

Identifier = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Positive = Annotated[float, Field(gt=0, allow_inf_nan=False)]
NonNegative = Annotated[float, Field(ge=0, allow_inf_nan=False)]
Finite = Annotated[float, Field(allow_inf_nan=False)]
Phase = Literal[1, 2, 3]
Check = Literal["voltage", "thermal", "source_capacity", "protection", "synchronism", "dynamics"]
STATIC_CHECKS = ("voltage", "thermal", "source_capacity")
FILES = ("task.json", "case.json", "snapshot.json", "fault.json", "rules.json")


class Record(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", allow_inf_nan=False)


class Horizon(Record):
    start: AwareDatetime
    end: AwareDatetime


class Budget(Record):
    solve_time_s: Annotated[int, Field(ge=1, le=60)]
    max_candidates: Annotated[int, Field(ge=1, le=20)]


class Task(Record):
    schema_version: Literal["restore-task/1.0"]
    project_id: Identifier
    snapshot_id: Identifier
    mode: Literal["post_fault_transfer"]
    policy_id: Identifier
    scope_ids: Annotated[list[Identifier], Field(min_length=1)]
    horizon: Horizon
    budgets: Budget
    target_load_ids: list[Identifier]
    required_checks: list[Check]


class Bus(Record):
    id: Identifier
    phases: Annotated[list[Phase], Field(min_length=1, max_length=3)]


class Branch(Record):
    id: Identifier
    from_bus: Identifier = Field(alias="from")
    to_bus: Identifier = Field(alias="to")
    phases: Annotated[list[Phase], Field(min_length=1, max_length=3)]
    r_ohm: Positive
    x_ohm: NonNegative
    mutual_r_ohm: NonNegative
    mutual_x_ohm: NonNegative
    ampacity_a: Positive


class Tie(Branch):
    operable: StrictBool
    switch_type: Literal["load_break_switch", "circuit_breaker", "non_load_break"]
    close_seconds: Positive


class Load(Record):
    id: Identifier
    bus: Identifier
    phases: Annotated[list[Phase], Field(min_length=1, max_length=3)]
    p_kw: Positive
    q_kvar: Finite
    essential: StrictBool
    clpu_factor: Annotated[float, Field(ge=1, allow_inf_nan=False)]


class Source(Record):
    id: Identifier
    bus: Identifier
    phases: Annotated[list[Phase], Field(min_length=3, max_length=3)]
    p_limit_kw: Positive
    q_limit_kvar: Positive
    available_kva: Positive
    reserve_kva: NonNegative
    voltage_pu: Positive
    r1_ohm: Positive
    x1_ohm: NonNegative
    r0_ohm: Positive
    x0_ohm: NonNegative
    available: StrictBool


class Grid(Record):
    name: Identifier
    base_kv_ll: Positive
    scope_ids: Annotated[list[Identifier], Field(min_length=1)]
    buses: Annotated[list[Bus], Field(min_length=1)]
    lines: list[Branch]
    ties: list[Tie]
    loads: Annotated[list[Load], Field(min_length=1)]
    sources: Annotated[list[Source], Field(min_length=1)]


class Snapshot(Record):
    snapshot_id: Identifier
    observed_at: AwareDatetime
    received_at: AwareDatetime
    source_ref: Identifier
    quality: Literal["verified"]
    branches: dict[Identifier, Literal["OPEN", "CLOSED", "UNKNOWN"] | StrictBool]


class Fault(Record):
    fault_id: Identifier
    branch: Identifier
    confirmed: StrictBool
    isolation_confirmed: StrictBool
    grounding_confirmed: StrictBool
    must_open: list[Identifier]
    forbidden_buses: list[Identifier]
    permission_ref: Identifier
    permission_valid_until: AwareDatetime


class SharedLimit(Record):
    id: Identifier
    source_ids: Annotated[list[Identifier], Field(min_length=1)]
    available_kva: Positive


class Policy(Record):
    policy_id: Identifier
    source_ref: Identifier
    max_snapshot_age_s: Annotated[int, Field(ge=1, le=604800)]
    v_min_pu: Positive
    v_max_pu: Positive
    allowed_ties: list[Identifier]
    wait_seconds: NonNegative
    shared_limits: list[SharedLimit]


FILE_SCHEMAS = dict(zip(FILES, (Task, Grid, Snapshot, Fault, Policy), strict=True))


def input_schema() -> dict:
    return {filename: model.model_json_schema() for filename, model in FILE_SCHEMAS.items()}


@dataclass(frozen=True)
class Bundle:
    task: Task
    grid: Grid
    snapshot: Snapshot
    fault: Fault
    policy: Policy
    hashes: dict[str, str]
    documents: dict[str, bytes]

    @property
    def states(self) -> dict[str, bool]:
        return {key: value is True or value == "CLOSED" for key, value in self.snapshot.branches.items()}

    @property
    def branches(self) -> dict[str, Branch]:
        return {branch.id: branch for branch in [*self.grid.lines, *self.grid.ties]}

    @property
    def horizon_seconds(self) -> float:
        return (self.task.horizon.end - self.task.horizon.start).total_seconds()

    @property
    def fingerprint(self) -> str:
        return sha256(json.dumps(self.hashes, sort_keys=True).encode()).hexdigest()


def issue(code: str, field: str, detail: str) -> dict:
    return {"code": code, "field": field, "detail": detail}


def read_bundle(case: Path) -> tuple[Bundle | None, list[dict]]:
    problems, records, documents = [], [], {}
    for filename, schema in FILE_SCHEMAS.items():
        try:
            raw = (case / filename).read_bytes()
            documents[filename] = raw
            records.append(schema.model_validate_json(raw.decode("utf-8-sig")))
        except OSError:
            problems.append(issue("missing_file", filename, "缺少所需文件"))
        except UnicodeError:
            problems.append(issue("encoding", filename, "请提供 UTF-8 JSON"))
        except ValidationError as error:
            problems.extend(issue(row["type"], filename + ":" + ".".join(map(str, row["loc"])), row["msg"])
                            for row in error.errors(include_input=False, include_url=False))
    if problems:
        return None, problems
    bundle = Bundle(*records, {name: sha256(raw).hexdigest() for name, raw in documents.items()}, documents)
    return bundle, validate_relations(bundle)


def duplicate_ids(items) -> bool:
    ids = [item.id for item in items]
    return len(ids) != len(set(ids))


def validate_relations(bundle: Bundle) -> list[dict]:
    task, grid, snap, fault, policy = bundle.task, bundle.grid, bundle.snapshot, bundle.fault, bundle.policy
    problems = []
    buses = {bus.id: set(bus.phases) for bus in grid.buses}
    branches = bundle.branches
    load_ids = {load.id for load in grid.loads}
    sources = {source.id for source in grid.sources}
    for field, rows in (("buses", grid.buses), ("branches", [*grid.lines, *grid.ties]),
                        ("loads", grid.loads), ("sources", grid.sources), ("shared_limits", policy.shared_limits)):
        if duplicate_ids(rows):
            problems.append(issue("duplicate_id", field, "设备或容量分组编号重复"))
    for row in [*grid.buses, *grid.lines, *grid.ties, *grid.loads, *grid.sources]:
        if len(set(row.phases)) != len(row.phases):
            problems.append(issue("duplicate_phase", row.id, "相别重复"))
    for branch in branches.values():
        phases = set(branch.phases)
        if branch.from_bus == branch.to_bus or any(not phases <= buses.get(bus, set())
                                                   for bus in (branch.from_bus, branch.to_bus)):
            problems.append(issue("invalid_terminal", branch.id, "线路端点不存在、相别不匹配或端点相同"))
        if len(phases) > 1 and (branch.mutual_r_ohm >= branch.r_ohm or branch.mutual_x_ohm > branch.x_ohm):
            problems.append(issue("invalid_impedance", branch.id, "互阻抗应处于支持的相同对角线阻抗范围内"))
    for row in [*grid.loads, *grid.sources]:
        if not set(row.phases) <= buses.get(row.bus, set()):
            problems.append(issue("invalid_terminal", row.id, "负荷或电源端子和相别不匹配"))
    for row in grid.sources:
        if row.reserve_kva >= row.available_kva:
            problems.append(issue("invalid_reserve", row.id, "源侧备用必须小于可用容量"))
    active_sources = [source.bus for source in grid.sources if source.available]
    if not active_sources or len(set(active_sources)) != len(active_sources):
        problems.append(issue("source_reference", "sources", "需有合格电源，且同一母线只允许一个等值参考源"))
    for limit in policy.shared_limits:
        if not set(limit.source_ids) <= sources or len(set(limit.source_ids)) != len(limit.source_ids):
            problems.append(issue("shared_source_ref", limit.id, "共享容量包含未知或重复的电源"))
    if set(task.scope_ids) != set(grid.scope_ids):
        problems.append(issue("scope_mismatch", "task.scope_ids", "单断面原型要求导入已按任务范围裁定的网架"))
    if set(task.target_load_ids) - load_ids:
        problems.append(issue("unknown_target", "task.target_load_ids", "恢复目标引用了未知负荷"))
    if task.snapshot_id != snap.snapshot_id or task.policy_id != policy.policy_id:
        problems.append(issue("version_mismatch", "task.json", "断面或规则版本与任务引用不一致"))
    if not 0 < bundle.horizon_seconds <= 24 * 3600:
        problems.append(issue("invalid_horizon", "task.horizon", "研究窗须为正且不超过 24 小时"))
    start = task.horizon.start
    if not snap.observed_at <= snap.received_at <= start or (start - snap.observed_at).total_seconds() > policy.max_snapshot_age_s:
        problems.append(issue("stale_snapshot", "snapshot.observed_at", "断面超期或在研究起始时尚不可用"))
    if fault.permission_valid_until < task.horizon.end:
        problems.append(issue("expired_permission", "fault.permission_valid_until", "工作许可未覆盖研究窗"))
    if set(snap.branches) != set(branches):
        problems.append(issue("snapshot_coverage", "snapshot.branches", "断面必须逐项覆盖网架中的线路与联络"))
    problems.extend(issue("unknown_switch", branch, "开关位置未知，禁止进入推演")
                    for branch, state in snap.branches.items() if state == "UNKNOWN")
    if not {fault.branch, *fault.must_open} <= set(branches) or not set(fault.forbidden_buses) <= set(buses):
        problems.append(issue("invalid_fault_boundary", "fault.json", "故障、必断开关或禁送区引用了未知设备"))
    if not all((fault.confirmed, fault.isolation_confirmed, fault.grounding_confirmed)):
        problems.append(issue("unconfirmed_isolation", "fault.json", "缺少已经确认的故障、隔离或接地状态"))
    if policy.v_min_pu >= policy.v_max_pu or not set(policy.allowed_ties) <= {tie.id for tie in grid.ties}:
        problems.append(issue("invalid_policy", "rules.json", "电压限值次序或允许联络清单有误"))
    return problems
