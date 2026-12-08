"""Assemble and validate an edited recovery study without modifying its source model."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from contract import issue, read_bundle
import workflow


def edited_documents(model: Path, request: dict) -> dict:
    base, _ = read_bundle(model)
    if base is None:
        raise ValueError("该模型缺少有效的恢复表单模板，请检查五份输入文件")
    documents = {name: json.loads(data.decode("utf-8-sig")) for name, data in base.documents.items()}
    task, grid = documents["task.json"], documents["case.json"]
    snapshot, fault, rules = (documents[key] for key in ("snapshot.json", "fault.json", "rules.json"))
    branch = request["fault_branch"]
    if branch not in base.branches:
        raise ValueError("请选择模型中实际存在的故障支路")

    states = request["branches"]
    if not isinstance(states, dict) or set(states) != set(base.branches) or any(
        state not in ("OPEN", "CLOSED", "UNKNOWN") for state in states.values()
    ):
        raise ValueError("开关位置必须逐项覆盖模型，请重新载入任务表单")

    essential = set(request["essential_load_ids"])
    if essential - {load.id for load in base.grid.loads}:
        raise ValueError("重要负荷清单包含未知负荷")

    grid["name"] = request["study_name"].strip()
    for load in grid["loads"]:
        load["essential"] = load["id"] in essential
    snapshot.update({"observed_at": request["observed_at"], "received_at": request["received_at"],
                     "source_ref": request["source_ref"].strip(), "branches": states})
    fault.update({"branch": branch, "must_open": list(dict.fromkeys([branch, *request["must_open"]])),
                  "forbidden_buses": request["forbidden_buses"], "confirmed": request["fault_confirmed"],
                  "isolation_confirmed": request["isolation_confirmed"], "grounding_confirmed": request["grounding_confirmed"],
                  "permission_ref": request["permission_ref"].strip(),
                  "permission_valid_until": request["permission_valid_until"]})
    task.update({"horizon": {"start": request["start"], "end": request["end"]},
                 "target_load_ids": request["target_load_ids"], "required_checks": request["required_checks"],
                 "budgets": {"solve_time_s": request["solve_time_s"], "max_candidates": request["max_candidates"]}})
    rules["allowed_ties"] = request["allowed_ties"]

    # Equivalent edits against the same original bundle retain a deterministic identity.
    fingerprint = json.dumps(documents, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    token = sha256(fingerprint.encode("utf-8")).hexdigest()[:16]
    task["snapshot_id"] = snapshot["snapshot_id"] = f"study-{token}-snapshot"
    task["policy_id"] = rules["policy_id"] = f"study-{token}-policy"
    fault["fault_id"] = f"study-{token}-fault"
    return documents


def submit_study(model: Path, request: dict, run_root: Path) -> dict:
    action = request["action"]
    if action not in ("validate", "run"):
        raise ValueError("请选择运行预检或提交恢复分析")
    documents = edited_documents(model, request)
    with TemporaryDirectory(prefix="restore-study-") as temporary:
        folder = Path(temporary)
        for name, document in documents.items():
            (folder / name).write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding="utf-8")
        report = workflow.validation_result(folder)
        if request["snapshot_verified"] is not True:
            report["issues"].append(issue("unverified_switch_positions", "snapshot.branches", "尚未确认各设备开关位置"))
            report["status"] = "precheck_blocked"
        if not documents["case.json"]["name"]:
            report["issues"].append(issue("missing_study_name", "case.name", "请输入任务名称"))
            report["status"] = "precheck_blocked"
        if action == "run" and report["status"] == "ready":
            return workflow.analyze(folder, run_root)
        return report
