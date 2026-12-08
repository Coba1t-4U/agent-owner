# -*- coding: utf-8 -*-
"""给 DSH 插件调用的单行 JSON 桥。

约定：一次调用只向 stdout 打印**一行** JSON，不打印其它内容；
耗时日志一律走 stderr，避免污染协议。

命令：
    status
    analyze --case <dir> [--out <dir>]
    ask --run <dir> --question <text>
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _emit(obj: dict) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def _fail(code: str, message: str, **extra) -> int:
    _emit({"ok": False, "error": {"code": code, "message": message, **extra}})
    return 1


def cmd_status(args) -> int:
    from . import __version__
    from .llm_local import status as llm_status
    from .opendss_engine import engine_info

    _emit({"ok": True, "agent_version": __version__,
           "opendss": engine_info(), "llm": llm_status()})
    return 0


def cmd_analyze(args) -> int:
    from .pipeline import analyze

    case = Path(args.case).expanduser().resolve()
    if not case.is_dir():
        return _fail("CASE_NOT_FOUND", "算例目录不存在：%s" % case)
    out = Path(args.out).expanduser().resolve() if args.out else None
    try:
        result = analyze(case, out)
    except Exception as exc:  # noqa: BLE001
        return _fail("ANALYZE_FAILED", "%s: %s" % (type(exc).__name__, exc))
    _emit({"ok": True, "summary": result["summary"],
           "case": result["case"], "snapshot": result["snapshot"],
           "candidates": [
               {"id": c["id"], "tie_id": c["tie_id"], "conclusion": c["conclusion"],
                "restored_load_kw": c["restored_load_kw"],
                "restored_essential_kw": c["restored_essential_kw"],
                "gates": [{"gate": g["gate"], "verdict": g["verdict"],
                           "reasons": [r.get("detail") for r in g.get("reasons", [])]}
                          for g in c["gates"]]}
               for c in result["candidates"]]})
    return 0


def cmd_ask(args) -> int:
    from . import qa

    run = Path(args.run).expanduser().resolve()
    result_file = run / "result.json"
    if not result_file.is_file():
        return _fail("RESULT_NOT_FOUND", "运行目录缺少 result.json：%s" % run)
    result = json.loads(result_file.read_text(encoding="utf-8"))
    ans = qa.answer(args.question, result, allow_llm=not args.no_llm)
    _emit({"ok": True, "answer": ans["answer"], "source": ans["source"]})
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="rs_agent.bridge")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("status")
    s.set_defaults(func=cmd_status)

    a = sub.add_parser("analyze")
    a.add_argument("--case", required=True)
    a.add_argument("--out", default=None)
    a.set_defaults(func=cmd_analyze)

    q = sub.add_parser("ask")
    q.add_argument("--run", required=True)
    q.add_argument("--question", required=True)
    q.add_argument("--no-llm", action="store_true")
    q.set_defaults(func=cmd_ask)

    args = p.parse_args(argv)
    try:
        return args.func(args)
    except Exception as exc:  # noqa: BLE001
        return _fail("UNEXPECTED", "%s: %s" % (type(exc).__name__, exc))


if __name__ == "__main__":
    raise SystemExit(main())
