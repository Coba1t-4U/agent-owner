# -*- coding: utf-8 -*-
"""算例数据模型：母线、支路（线路/联络）、负荷、电源。

设计口径（与设计文档 V1.2 第 3 章一致）：
* 内部功率 kW/kvar，电压 kV，电流 A，阻抗 ohm，长度 km；
* 支路状态用「闭合=1 / 断开=0」的一个布尔量表示；
* 所有 ID 作为字符串，不以名称作主键。
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable


class CaseError(ValueError):
    """算例结构或引用错误。"""


def _req(d: dict, key: str, where: str) -> Any:
    if key not in d:
        raise CaseError(f"{where} 缺少字段 {key}")
    return d[key]


@dataclass(frozen=True)
class Bus:
    id: str
    kv: float
    name: str = ""


@dataclass(frozen=True)
class Branch:
    """线路或联络开关支路。kind: line | tie"""

    id: str
    frm: str
    to: str
    r_ohm: float
    x_ohm: float
    amp_a: float
    kind: str = "line"
    name: str = ""

    @property
    def is_tie(self) -> bool:
        return self.kind == "tie"


@dataclass(frozen=True)
class Load:
    id: str
    bus: str
    p_kw: float
    q_kvar: float
    name: str = ""
    essential: bool = False
    controllable: bool = True


@dataclass(frozen=True)
class Source:
    id: str
    bus: str
    v_pu: float = 1.0
    short_mva: float = 300.0
    name: str = ""


@dataclass
class Network:
    name: str
    base_kv: float
    buses: dict[str, Bus]
    branches: dict[str, Branch]
    loads: dict[str, Load]
    sources: dict[str, Source]
    source_path: Path | None = None

    # ---- 查询 ----
    def loads_at(self, bus_id: str) -> list[Load]:
        return [l for l in self.loads.values() if l.bus == bus_id]

    def ties(self) -> list[Branch]:
        return [b for b in self.branches.values() if b.is_tie]

    def lines(self) -> list[Branch]:
        return [b for b in self.branches.values() if not b.is_tie]

    def incident(self, bus_id: str, status: dict[str, bool]) -> list[Branch]:
        return [
            b
            for b in self.branches.values()
            if status.get(b.id, False) and (b.frm == bus_id or b.to == bus_id)
        ]

    def other_end(self, branch: Branch, bus_id: str) -> str:
        return branch.to if branch.frm == bus_id else branch.frm

    def validate(self) -> None:
        for b in self.branches.values():
            if b.frm not in self.buses:
                raise CaseError(f"支路 {b.id} 的母线 {b.frm} 不存在")
            if b.to not in self.buses:
                raise CaseError(f"支路 {b.id} 的母线 {b.to} 不存在")
            if b.amp_a <= 0:
                raise CaseError(f"支路 {b.id} 的载流限额必须为正")
        for l in self.loads.values():
            if l.bus not in self.buses:
                raise CaseError(f"负荷 {l.id} 的母线 {l.bus} 不存在")
        for s in self.sources.values():
            if s.bus not in self.buses:
                raise CaseError(f"电源 {s.id} 的母线 {s.bus} 不存在")
        if not self.sources:
            raise CaseError("算例至少需要一个电源")


def load_case(case_dir: str | Path) -> tuple[Network, dict[str, bool], dict, dict]:
    """读取算例目录：case.json / snapshot.json / fault.json / rules.json。"""
    case_dir = Path(case_dir)
    case_file = case_dir / "case.json"
    if not case_file.is_file():
        raise CaseError(f"找不到 {case_file}")
    raw = json.loads(case_file.read_text(encoding="utf-8"))

    buses = {
        b["id"]: Bus(id=b["id"], kv=float(b.get("kv", raw.get("base_kv", 10.0))), name=b.get("name", ""))
        for b in raw.get("buses", [])
    }
    branches: dict[str, Branch] = {}
    for b in raw.get("lines", []):
        branches[b["id"]] = Branch(
            id=b["id"], frm=b["from"], to=b["to"],
            r_ohm=float(b["r_ohm"]), x_ohm=float(b["x_ohm"]),
            amp_a=float(b.get("ampacity_a", 400)), kind="line", name=b.get("name", ""),
        )
    for b in raw.get("ties", []):
        branches[b["id"]] = Branch(
            id=b["id"], frm=b["from"], to=b["to"],
            r_ohm=float(b.get("r_ohm", 0.2)), x_ohm=float(b.get("x_ohm", 0.25)),
            amp_a=float(b.get("ampacity_a", 300)), kind="tie", name=b.get("name", ""),
        )
    loads = {
        l["id"]: Load(
            id=l["id"], bus=l["bus"], p_kw=float(l["p_kw"]), q_kvar=float(l.get("q_kvar", 0.0)),
            name=l.get("name", ""), essential=bool(l.get("essential", False)),
        )
        for l in raw.get("loads", [])
    }
    sources = {
        s["id"]: Source(
            id=s["id"], bus=s["bus"], v_pu=float(s.get("v_pu", 1.0)),
            short_mva=float(s.get("short_mva", 300.0)), name=s.get("name", ""),
        )
        for s in raw.get("sources", [])
    }

    net = Network(
        name=raw.get("name", case_dir.name), base_kv=float(raw.get("base_kv", 10.0)),
        buses=buses, branches=branches, loads=loads, sources=sources, source_path=case_file,
    )
    net.validate()

    snap_file = case_dir / "snapshot.json"
    snapshot = json.loads(snap_file.read_text(encoding="utf-8")) if snap_file.is_file() else {}
    status: dict[str, bool] = {}
    for b in branches.values():
        default = not b.is_tie
        status[b.id] = bool(snapshot.get("branches", {}).get(b.id, default))

    fault_file = case_dir / "fault.json"
    fault = json.loads(fault_file.read_text(encoding="utf-8")) if fault_file.is_file() else {}

    rules_file = case_dir / "rules.json"
    rules = json.loads(rules_file.read_text(encoding="utf-8")) if rules_file.is_file() else {}
    rules.setdefault("v_min_pu", 0.93)
    rules.setdefault("v_max_pu", 1.07)
    rules.setdefault("ampacity_factor", 1.0)
    rules.setdefault("max_candidates", 12)

    return net, status, fault, rules
