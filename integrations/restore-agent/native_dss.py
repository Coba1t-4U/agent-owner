"""Constrained OpenDSS snapshot import and comparison data.

Study input files are data. File references resolve only within the submitted
bundle, and only the supported electrical directives reach the DSS engine.
"""
from __future__ import annotations

from collections import Counter
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re

from opendssdirect import dss

SCRIPT = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,90}\.dss\Z", re.IGNORECASE)
ELEMENT = r"[a-z][a-z0-9_]*\.[a-z0-9_-][a-z0-9_.-]*"
CLASSES = {"circuit", "vsource", "line", "linecode", "transformer", "xfmrcode",
           "load", "capacitor", "reactor", "regcontrol", "capcontrol", "generator", "pvsystem"}
SAFE_TEXT = re.compile(r"[a-zA-Z0-9_ .()\[\],=+*|%\t'\x22-]+\Z")
FILE_PROPERTY = re.compile(r"\b(?:file|filename|csvfile|dblfile|sngfile|csv)\s*=", re.IGNORECASE)
SETTINGS = {"defaultbasefrequency", "basefrequency", "voltagebases", "controlmode",
            "maxcontroliter", "maxiterations", "tolerance", "algorithm", "loadmult", "mode"}
MAX_COMMANDS = 50_000


def _catalog(files: dict[str, str]) -> dict:
    if not isinstance(files, dict) or not 0 < len(files) <= 100:
        raise ValueError("请选择 1 至 100 份 DSS 脚本")
    folded = {}
    for name, text in files.items():
        if not isinstance(name, str) or not SCRIPT.fullmatch(name) or not isinstance(text, str):
            raise ValueError("DSS 文件名请使用英文字母、数字、连字号或点")
        if name.casefold() in folded:
            raise ValueError("DSS 文件名重复")
        folded[name.casefold()] = (name, text)
    if sum(len(text.encode("utf-8")) for _, text in folded.values()) > 8 * 1024 * 1024:
        raise ValueError("DSS 输入包超过 8 MB")
    return folded


def _logical_lines(content: str):
    # Preserve source line numbers even when block comments span many lines.
    content = re.sub(r"/\*.*?\*/", lambda match: "\n" * match[0].count("\n"), content, flags=re.DOTALL)
    pending = None
    for number, line in enumerate(content.splitlines(), 1):
        command = re.split(r"!|//", line, maxsplit=1)[0].strip()
        if not command:
            continue
        if command.startswith("~") and pending:
            pending = (pending[0], pending[1] + " " + command[1:].lstrip())
            continue
        if pending:
            yield pending
        pending = (number, command)
    if pending:
        yield pending


def _program(files: dict, entry: str):
    if not isinstance(entry, str) or entry.casefold() not in files:
        raise ValueError("入口脚本必须在本次导入的 DSS 文件内")
    classes = Counter()
    ignored = Counter()
    commands = []

    def include(key: str, from_stack: set):
        if key in from_stack or len(from_stack) >= 16:
            raise ValueError("DSS 脚本引用存在循环或层次过深")
        if key not in files:
            raise ValueError(f"缺少同一输入包中的 DSS 文件 {key}")
        name, contents = files[key]
        for number, line in _logical_lines(contents):
            # Tabs are supported as normal OpenDSS whitespace.
            words = line.split(maxsplit=1)
            head = words[0].lower()
            args = words[1].strip() if len(words) > 1 else ""
            location = f"{name} 第 {number} 行"
            if head in {"redirect", "compile"}:
                ref = args.strip("()[]\"'")
                if not SCRIPT.fullmatch(ref):
                    raise ValueError(f"{location} 只允许引用输入包内的 DSS 文件名")
                include(ref.casefold(), from_stack | {key})
                continue
            if head in {"buscoords", "setbusxy", "plot", "show", "export"}:
                ignored[head] += 1
                continue
            if head in {"solve", "calcv", "calcvoltagebases"} and not args:
                ignored[head] += 1
                continue
            if not SAFE_TEXT.fullmatch(re.sub(r"(?<=\s)/(?=[\s)])", "", line)) or FILE_PROPERTY.search(line):
                raise ValueError(f"{location} 含不支持的命令字符或外部数据引用")
            if head in {"new", "edit"}:
                target = args.split(maxsplit=1)[0] if args else ""
                target = target[7:] if target.lower().startswith("object=") else target
                cls = target.partition('.')[0].lower()
                if cls not in CLASSES or not re.fullmatch(ELEMENT, target, re.I):
                    raise ValueError(f"{location} 不支持的器件类型")
                if head == "new":
                    classes[cls] += 1
            elif head == "set":
                keys = [match.lower() for match in re.findall(r"([a-z]+)\s*=", args, re.I)]
                if not keys or len(keys) != args.count("=") or set(keys) - SETTINGS:
                    raise ValueError(f"{location} 不支持的潮流设置")
                mode = re.search(r"\bmode\s*=\s*(\w+)", args, re.I)
                if mode and mode[1].lower() not in {"snapshot", "snap"}:
                    raise ValueError(f"{location} 导入页仅执行基准断面潮流")
            elif head in {"open", "close"}:
                if not re.fullmatch(r"line\.[a-z0-9_.-]+(?:\s+(?:term=)?[12])?(?:\s+(?:cond=)?[0-3])?", args, re.I):
                    raise ValueError(f"{location} 仅支持标明线路与端子的断面开关状态")
            elif head != "clear" or args:
                # The upstream 123 feeder uses direct RegControl property assignments.
                match = re.fullmatch(rf"({ELEMENT})\.(\w+\s*=.*)", line, re.I)
                if not match or match[1].split(".")[0].lower() not in CLASSES:
                    raise ValueError(f"{location} 不支持的 DSS 指令 {head[:40]}")
                line = f"Edit {match[1]} {match[2]}"
            commands.append((location, line))
            if len(commands) > MAX_COMMANDS:
                raise ValueError("展开后的 DSS 指令数量超过本地导入上限")

    include(entry.casefold(), set())
    return commands, classes, ignored


def solve(files: dict[str, str], entry: str):
    catalog = _catalog(files)
    commands, classes, ignored = _program(catalog, entry)
    context = dss.NewContext()
    context.Basic.AllowChangeDir(False)
    context.Basic.AllowDOScmd(False)
    context.Basic.AllowForms(False)
    context.Basic.AllowEditor(False)
    location = "入口"
    try:
        for location, command in commands:
            context.Command(command)
        if not context.Circuit.Name():
            raise ValueError("缺少 New Circuit")
        location = "基准潮流"
        if not any(re.match(r"set\s+voltagebases\s*=", command, re.I) for _, command in commands):
            base = context.Vsources.BasekV()
            if classes["transformer"] or base <= 0:
                raise ValueError("请提供模型实际使用的 Set VoltageBases")
            context.Command(f"Set VoltageBases=[{base:g}]")
        context.Command("Set MaxIterations=60 MaxControlIter=100")
        context.Command("CalcVoltageBases")
        context.Solution.Solve()
        if not context.Solution.Converged():
            raise ValueError("OpenDSS 未收敛")
    except (RuntimeError, ValueError) as error:
        raise ValueError(f"{location}：{error}") from error

    buses = []
    measured = []
    for name in context.Circuit.AllBusNames():
        context.Circuit.SetActiveBus(name)
        phases = [{"phase": phase, "pu": abs(raw)} for phase, raw in
                  zip(context.Bus.Nodes(), context.Bus.puVmagAngle()[::2], strict=True) if isfinite(raw)]
        measured.extend(row["pu"] for row in phases if row["pu"] > 1e-5)
        buses.append({"name": name, "kv_ln": context.Bus.kVBase(), "phases": phases})
    total = context.Circuit.TotalPower()
    configured_kw = sum(context.Loads.kW() for _ in context.Loads)
    configured_kvar = sum(context.Loads.kvar() for _ in context.Loads)
    model_id = sha256(json.dumps([files, entry], ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:24]
    return context, {
        "model_id": model_id, "entry": entry, "buses": buses, "bus_count": context.Circuit.NumBuses(),
        "phase_node_count": context.Circuit.NumNodes(), "converged": True, "classes": dict(classes),
        "ignored": dict(ignored), "configured_load_kw": configured_kw, "configured_load_kvar": configured_kvar,
        "input_kw": -total[0], "input_kvar": -total[1],
        "energized_voltage_min": min(measured) if measured else None,
        "energized_voltage_max": max(measured) if measured else None,
    }
