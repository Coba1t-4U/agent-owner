"""Persist DSS inputs and translate the supported radial, single-voltage subset."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from math import isclose, sqrt
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from contract import read_bundle
import engines
import native_dss

CATALOG_KEY = re.compile(r"(?:ieee13|ieee123|large1201|[0-9a-f]{24})\Z")
COMPLEX = {"transformer", "xfmrcode", "regcontrol", "capacitor", "capcontrol", "reactor", "generator", "pvsystem"}


def catalog(root: Path) -> dict:
    if not root.is_dir():
        return {}
    items = {}
    for folder in sorted(root.iterdir()):
        manifest = folder / "manifest.json"
        if not (CATALOG_KEY.fullmatch(folder.name) and manifest.is_file()):
            continue
        items[folder.name] = json.loads(manifest.read_text(encoding="utf-8"))
    return items


def package(root: Path, key: str) -> tuple[dict, dict]:
    manifest = catalog(root).get(key)
    if not manifest:
        raise ValueError("未找到此 OpenDSS 模型")
    files = {}
    for filename in manifest["files"]:
        item = root / key / "dss" / filename
        if not native_dss.SCRIPT.fullmatch(filename) or not item.is_file() or item.resolve() != item.absolute():
            raise ValueError("DSS 包的文件清单不完整")
        files[filename] = item.read_text(encoding="utf-8-sig")
    return manifest, files


def _write(folder: Path, name: str, data: dict) -> None:
    (folder / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def persist(root: Path, files: dict, summary: dict, title: str, *, source_url="", key="") -> str:
    if not isinstance(title, str) or not 1 <= len(title.strip()) <= 85:
        raise ValueError("请输入 1 至 85 字的模型名称")
    key = key or summary["model_id"]
    if not CATALOG_KEY.fullmatch(key):
        raise ValueError("DSS 模型编号无效")
    root.mkdir(parents=True, exist_ok=True)
    final = root / key
    if final.is_dir():
        return key
    manifest = {"title": title.strip(), "entry": summary["entry"], "files": sorted(files),
                "model_id": summary["model_id"], "source_url": source_url}
    with TemporaryDirectory(prefix=".dss-upload-", dir=root) as tmp:
        stage = Path(tmp)
        (stage / "dss").mkdir()
        for name, text in files.items():
            if not native_dss.SCRIPT.fullmatch(name):
                raise ValueError("DSS 文件名无效")
            (stage / "dss" / name).write_text(text, encoding="utf-8")
        _write(stage, "manifest.json", manifest)
        _write(stage, "baseline.json", summary)
        try:
            stage.rename(final)
        except FileExistsError:
            if not final.is_dir():
                raise
    return key


def import_dss(root: Path, payload: dict) -> str:
    files, entry = payload["files"], payload["entry"]
    _, summary = native_dss.solve(files, entry)
    return persist(root, files, summary, payload["title"])


def recompute(root: Path, key: str) -> dict:
    manifest, files = package(root, key)
    _, summary = native_dss.solve(files, manifest["entry"])
    if summary["model_id"] != manifest["model_id"]:
        raise ValueError("DSS 输入与入库指纹不一致")
    return summary


def _phase_matrix(vector: list[float], n: int, name: str) -> tuple[float, float]:
    if len(vector) != n*n:
        raise ValueError(f"{name} 的阻抗矩阵尺寸不受支持")
    diagonal = vector[0]
    mutual = vector[1] if n > 1 else 0.
    if any(not isclose(value, diagonal if i//n == i%n else mutual, abs_tol=1e-9) for i, value in enumerate(vector)):
        raise ValueError(f"{name} 是非等值分相阻抗线路，仅可在原生潮流中复算")
    return diagonal, mutual


def _decode_native(context, summary: dict, rating: dict) -> tuple[dict, dict]:
    classifiers = set(summary["classes"]) & COMPLEX
    if classifiers:
        raise ValueError(f"原生模型含 {', '.join(sorted(classifiers))}，请使用原生潮流页面复算")
    sources = context.Vsources.AllNames()
    if len(sources) != 1:
        raise ValueError("恢复转换目前需要一个等值参考电源")
    source = sources[0]
    context.Vsources.Name(source)
    kv = context.Vsources.BasekV()
    pu = context.Vsources.PU()
    context.Circuit.SetActiveElement(f"Vsource.{source}")
    source_bus = context.CktElement.BusNames()[0].split(".")[0].lower()
    if context.CktElement.NumPhases() != 3 or any(
        not isclose(bus["kv_ln"] * sqrt(3), kv, abs_tol=.05) for bus in summary["buses"] if bus["kv_ln"] > 0
    ):
        raise ValueError("恢复转换仅支持同一电压等级且具有三相参考源的配网")
    r1, x1, r0, x0 = (float(context.Properties.Value(name)) for name in ("r1", "x1", "r0", "x0"))
    sources = [{"id": source, "bus": source_bus, "phases": [1,2,3], "available": True, "voltage_pu": pu,
                "r1_ohm": r1, "x1_ohm": x1, "r0_ohm": r0, "x0_ohm": x0,
                **{name: float(rating[name]) for name in ("available_kva","reserve_kva","p_limit_kw","q_limit_kvar")}}]
    buses = [{"id":row["name"].lower(), "phases":sorted(phase["phase"] for phase in row["phases"]
                                                     if phase["phase"] in (1,2,3))} for row in summary["buses"]]
    bus_phases = {row["id"]: set(row["phases"]) for row in buses}
    lines, ties, loads, states = [], [], [], {}
    for _ in context.Lines:
        name = context.Lines.Name()
        buses_raw = context.CktElement.BusNames()
        n = context.CktElement.NumPhases()
        terminals = context.CktElement.NumConductors()
        nodes = context.CktElement.NodeOrder()
        phases = nodes[:n]
        if terminals != n or phases != nodes[terminals:terminals+n] or not set(phases) <= {1,2,3}:
            raise ValueError(f"{name} 的端子相序或中性线超出恢复转换范围")
        left, right = (bus.split(".")[0].lower() for bus in buses_raw[:2])
        if not set(phases) <= bus_phases.get(left,set()) & bus_phases.get(right,set()):
            raise ValueError(f"{name} 的线路端子缺少可核对的母线相别")
        if any(abs(value)>1e-8 for value in context.Lines.CMatrix()):
            raise ValueError(f"{name} 含线路电容，保留原生潮流")
        r, mr = _phase_matrix(context.Lines.RMatrix(), n, name)
        x, mx = _phase_matrix(context.Lines.XMatrix(), n, name)
        length = context.Lines.Length()
        state = [context.CktElement.IsOpen(terminal, conductor) for terminal in (1,2) for conductor in range(1,n+1)]
        if context.CktElement.Enabled() and not (all(state[:n]) or all(state[n:]) or not any(state)):
            raise ValueError(f"{name} 含部分相别断开，不能直接转换")
        closed = context.CktElement.Enabled() and not any(state)
        states[name] = "CLOSED" if closed else "OPEN"
        edge = {"id":name,"from":left,"to":right,"phases":phases,"r_ohm":r*length, "x_ohm":x*length,
                "mutual_r_ohm":mr*length,"mutual_x_ohm":mx*length,"ampacity_a":context.Lines.NormAmps()}
        if context.Lines.IsSwitch() and not closed:
            ties.append({**edge, "operable":True, "switch_type":"load_break_switch", "close_seconds":10})
        else:
            lines.append(edge)
    for _ in context.Loads:
        if not context.CktElement.Enabled():
            continue
        name = context.Loads.Name()
        n = context.CktElement.NumPhases()
        phases = context.CktElement.NodeOrder()[:n]
        bus = context.CktElement.BusNames()[0].split(".")[0].lower()
        if context.Loads.Model() != 1 or context.Loads.IsDelta() or not set(phases) <= {1,2,3}:
            raise ValueError(f"{name} 的接线或负荷模型需要用原生潮流复算")
        loads.append({"id":name, "bus":bus, "phases":phases, "p_kw":context.Loads.kW(), "q_kvar":context.Loads.kvar(),
                      "essential":False, "clpu_factor":1})
    if not lines or not loads or any(not bus["phases"] for bus in buses):
        raise ValueError("恢复转换需要可识别的母线、负荷和线路")
    return {"base_kv_ll":kv,"buses":buses,"sources":sources,"lines":lines,"ties":ties,"loads":loads}, states


def convert_recovery(root: Path, key: str, imported: Path, rating: dict) -> str:
    manifest, files = package(root, key)
    context, summary = native_dss.solve(files, manifest["entry"])
    if summary["model_id"] != manifest["model_id"]:
        raise ValueError("DSS 输入与入库指纹不一致")
    grid, states = _decode_native(context, summary, rating)
    now = datetime.now(timezone.utc).replace(microsecond=0)
    scope = ["dss-" + summary["model_id"]]
    name = "DSS " + manifest["title"][:40] + " " + key[:8]
    grid.update({"name":name,"scope_ids":scope})
    version = sha256(json.dumps([key,grid,states],sort_keys=True).encode()).hexdigest()[:16]
    snapshot_id, policy_id = version+"-s1", version+"-p1"
    documents = {
        "case.json":grid,
        "snapshot.json":{"snapshot_id":snapshot_id,"observed_at":now.isoformat(),"received_at":now.isoformat(),
                         "source_ref":"OpenDSS 基准断面 · "+summary["model_id"],"quality":"verified","branches":states},
        "fault.json":{"fault_id":version+"-draft","branch":grid["lines"][0]["id"],"confirmed":False,
                      "isolation_confirmed":False,"grounding_confirmed":False,"must_open":[],"forbidden_buses":[],
                      "permission_ref":"待任务表单提供","permission_valid_until":now.isoformat()},
        "task.json":{"schema_version":"restore-task/1.0","project_id":scope[0],"snapshot_id":snapshot_id,
                     "mode":"post_fault_transfer","policy_id":policy_id,"scope_ids":scope,
                     "horizon":{"start":now.isoformat(),"end":(now+timedelta(hours=1)).isoformat()},
                     "budgets":{"solve_time_s":20,"max_candidates":3},"target_load_ids":[],"required_checks":[]},
        "rules.json":{"policy_id":policy_id,"source_ref":"恢复任务模板，复核后填写任务约束",
                      "max_snapshot_age_s":300,"v_min_pu":.95,"v_max_pu":1.05,"allowed_ties":[],"wait_seconds":0,
                      "shared_limits":[]},
    }
    imported.mkdir(parents=True,exist_ok=True)
    target = imported / name
    if target.exists():
        old = json.loads((target/"case.json").read_text(encoding="utf-8"))
        if old != grid:
            raise ValueError("已有同名恢复网架，当前输入与该网架不同")
        return name
    with TemporaryDirectory(prefix=".native-recovery-",dir=imported) as tmp:
        staging=Path(tmp)
        for filename, value in documents.items():
            _write(staging, filename, value)
        bundle, issues = read_bundle(staging)
        if bundle is None or any(row["code"] not in ("unconfirmed_isolation", "expired_permission") for row in issues):
            raise ValueError("DSS 网架无法转为恢复业务模型："+ "；".join(row["field"]+" "+row["detail"] for row in issues))
        network, topology_issues = engines.topology(bundle, bundle.states)
        if any(row["code"] in {"cycle","partial_phase","multiple_sources"} for row in topology_issues):
            raise ValueError("网架拓扑超出径向恢复计算范围")
        status, rows = engines.solve_ac(bundle, network, bundle.states, set())
        if status != "converged":
            raise ValueError("转换后的基础潮流未收敛")
        reference = {(bus["name"].lower(),phase["phase"]):phase["pu"] for bus in summary["buses"] for phase in bus["phases"]}
        if any(row["value"] is None or not isclose(row["value"],reference.get((row["object"],row["phase"]), float("nan")), abs_tol=.002)
               for row in rows if row["check"] == "voltage_min"):
            raise ValueError("转换后的逐相电压与原生模型差异超过 0.002 p.u.，继续使用原生潮流")
        staging.rename(target)
    return name
