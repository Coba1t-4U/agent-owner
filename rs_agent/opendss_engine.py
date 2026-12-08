# -*- coding: utf-8 -*-
"""OpenDSS 三相潮流适配器。

口径：
* 只对「闭合支路」建模；断开支路不进入电路（重新建算例，不靠开关命令）；
* 失电母线上的负荷置零，只对带电母线建负荷；
* 电压返回标幺值（相电压 / (kV/√3)），电流返回安培；
* 损耗接口返回 W，这里统一换算为 kW（设计文档 §10.2 的换算约定）。
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import tempfile
from pathlib import Path
from typing import Any

from .model import Network
from .topology import energized_buses

_PYLIB_HINT = Path(__file__).resolve().parents[1] / "local_pylibs.json"


def _ensure_opendss():
    try:
        import opendssdirect as dss  # noqa: F401
        return dss
    except ImportError:
        pass
    # 允许通过 local_pylibs.json 指向工程外的引擎库（体积大，不随仓库分发）
    if _PYLIB_HINT.is_file():
        try:
            cfg = json.loads(_PYLIB_HINT.read_text(encoding="utf-8"))
            for p in cfg.get("opendss", []):
                if p and p not in sys.path and Path(p).is_dir():
                    sys.path.insert(0, p)
        except Exception:
            pass
    import opendssdirect as dss  # noqa: F401
    return dss


def engine_info() -> dict:
    try:
        dss = _ensure_opendss()
        return {"ok": True, "name": "OpenDSS", "version": getattr(dss, "__version__", "unknown")}
    except Exception as exc:  # pragma: no cover
        return {"ok": False, "name": "OpenDSS", "error": f"{type(exc).__name__}: {exc}"}


def build_dss(net: Network, status: dict[str, bool]) -> str:
    """把网络与断面对应成 OpenDSS 脚本文本。"""
    live = energized_buses(net, status)
    lines: list[str] = []
    lines.append("Clear")
    lines.append(f"New Circuit.RS basekv={net.base_kv:g} pu=1.0 phases=3")
    # 电源：每个电源母线一台 Vsource；首个复用 Circuit 自带 source
    first = True
    for src in net.sources.values():
        if src.bus not in live:
            continue
        if first:
            lines.append(f"Edit Vsource.Source bus1={src.bus} basekv={net.base_kv:g} pu={src.v_pu:g}")
            first = False
        else:
            lines.append(
                f"New Vsource.{src.id} bus1={src.bus} basekv={net.base_kv:g} pu={src.v_pu:g} phases=3"
            )
    for br in net.branches.values():
        if not status.get(br.id, False):
            continue
        if br.frm not in live and br.to not in live:
            continue
        lines.append(
            f"New Line.{br.id} bus1={br.frm} bus2={br.to} phases=3 basefreq=50 "
            f"r1={br.r_ohm:g} x1={br.x_ohm:g} r0={br.r_ohm * 3:g} x0={br.x_ohm * 3:g} "
            f"c1=0 c0=0 length=1 units=km"
        )
    for ld in net.loads.values():
        if ld.bus not in live:
            continue
        bus_kv = net.buses[ld.bus].kv
        lines.append(
            f"New Load.{ld.id} bus1={ld.bus} phases=3 conn=wye kv={bus_kv:g} "
            f"kw={ld.p_kw:g} kvar={ld.q_kvar:g}"
        )
    lines.append(f"Set voltagebases=[{net.base_kv:g}]")
    lines.append("Calcvoltagebases")
    lines.append("Set maxiterations=40")
    lines.append("Set maxcontroliter=20")
    lines.append("Solve")
    return "\n".join(lines) + "\n"


def solve(net: Network, status: dict[str, bool], keep_script: Path | None = None) -> dict[str, Any]:
    """执行一次三相潮流，返回结构化结果。"""
    dss = _ensure_opendss()
    script = build_dss(net, status)

    # 注意：OpenDSS 会持有 .dss 文件句柄，不能用 TemporaryDirectory 自动清理
    if keep_script is not None:
        path = Path(keep_script)
        path.parent.mkdir(parents=True, exist_ok=True)
    else:
        digest = hashlib.sha1(script.encode("utf-8")).hexdigest()[:12]
        path = Path(tempfile.gettempdir()) / "rs_dss" / (digest + ".dss")
        path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(script, encoding="utf-8")
    dss.Text.Command("Clear")
    dss.Text.Command('Compile "%s"' % path.as_posix())

    converged = bool(dss.Solution.Converged())
    live = energized_buses(net, status)

    bus_v: dict[str, dict[str, float]] = {}
    for bus_id, bus in net.buses.items():
        if bus_id not in live:
            continue
        dss.Circuit.SetActiveBus(bus_id)
        raw = list(dss.Bus.Voltages())
        nodes = list(dss.Bus.Nodes())
        mags = []
        for i in range(0, len(raw) - 1, 2):
            mags.append(abs(complex(raw[i], raw[i + 1])))
        base_v = bus.kv * 1000.0 / math.sqrt(3.0)
        pu = [m / base_v for m in mags] if base_v else []
        if pu:
            bus_v[bus_id] = {"min_pu": min(pu), "max_pu": max(pu), "phases": len(pu)}

    branch_i: dict[str, dict[str, float]] = {}
    for br in net.branches.values():
        if not status.get(br.id, False):
            continue
        if br.frm not in live or br.to not in live:
            continue
        dss.Circuit.SetActiveElement(f"Line.{br.id}")
        cur = list(dss.CktElement.Currents())
        mags = [abs(complex(cur[i], cur[i + 1])) for i in range(0, len(cur) - 1, 2)]
        if mags:
            branch_i[br.id] = {"max_a": max(mags), "min_a": min(mags), "n": len(mags)}

    losses = list(dss.Circuit.Losses())
    loss_kw = losses[0] / 1000.0 if losses else 0.0

    return {
        "engine": "OpenDSS",
        "engine_version": getattr(dss, "__version__", "unknown"),
        "converged": converged,
        "bus_voltage_pu": bus_v,
        "branch_current_a": branch_i,
        "loss_kw": round(loss_kw, 4),
        "energized_buses": sorted(live),
        "script": script,
    }
