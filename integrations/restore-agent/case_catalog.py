"""Case packages available to the recovery workbench and MCP service."""
from __future__ import annotations

import json
import re
from pathlib import Path

from contract import FILES

CATALOG = Path(__file__).with_name("desktop-case-library.json")
BUILTINS = Path(__file__).with_name("builtin-cases")
DSS_FILENAME = re.compile(r"[a-zA-Z0-9_-]+\.dss")


def scan_cases(root: Path, required: tuple[str, ...]) -> dict[str, Path]:
    if not root.is_dir():
        return {}
    root = root.resolve()
    cases = {}
    for candidate in sorted(root.iterdir()):
        if candidate.name.startswith(".") or not candidate.is_dir() or candidate.resolve() != candidate:
            continue
        if all((candidate / filename).is_file() and (candidate / filename).resolve().parent == candidate
               for filename in required):
            cases[candidate.name] = candidate
    return cases


def desktop_cases() -> dict[str, Path]:
    try:
        root = Path(json.loads(CATALOG.read_text(encoding="utf-8"))["folder"])
    except (OSError, KeyError, TypeError, ValueError):
        return {}
    return scan_cases(root, FILES) if root.is_absolute() else {}


def builtin_cases() -> dict[str, Path]:
    return scan_cases(BUILTINS, (*FILES, "description.txt"))


def native_files(case: Path) -> dict[str, Path]:
    return {
        file.name: file for file in sorted(case.glob("*.dss"))
        if DSS_FILENAME.fullmatch(file.name) and file.is_file() and file.resolve() == file
    }


def available_cases(imported: Path) -> dict[str, Path]:
    cases = {}
    for group in (desktop_cases(), scan_cases(imported, ("case.json",)), builtin_cases()):
        cases.update({name.casefold(): (name, path) for name, path in group.items()})
    return dict(sorted(cases.values()))
