# -*- coding: utf-8 -*-
"""命令行入口。

    python -m rs_agent analyze --case cases/demo_feeder --out runs/demo
    python -m rs_agent status
    python -m rs_agent llm-test
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__


def cmd_analyze(args) -> int:
    from .pipeline import analyze

    case_dir = Path(args.case).expanduser().resolve()
    out_dir = Path(args.out).expanduser().resolve() if args.out else None
    result = analyze(case_dir, out_dir, save_dss=not args.no_dss)
    s = result["summary"]
    print(json.dumps({
        "case": result["case"]["name"],
        "conclusion": s.get("conclusion"),
        "candidates": s.get("candidate_count", 0),
        "best": s.get("best"),
        "out": str(out_dir) if out_dir else None,
    }, ensure_ascii=False, indent=2))
    return 0


def cmd_status(args) -> int:
    from .opendss_engine import engine_info
    from .llm_local import status as llm_status

    print(json.dumps({
        "agent_version": __version__,
        "opendss": engine_info(),
        "llm": llm_status(),
    }, ensure_ascii=False, indent=2))
    return 0


def cmd_llm_test(args) -> int:
    from .llm_local import chat, start, status

    st = status()
    print(json.dumps(st, ensure_ascii=False, indent=2))
    if not st.get("available"):
        return 2
    port = start()
    if not port:
        print("llama-server 启动失败", file=sys.stderr)
        return 3
    out = chat("用一句话说明你能做什么。", context="这是连通性测试。")
    print(json.dumps({"port": port, "answer": out}, ensure_ascii=False, indent=2))
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="rs_agent")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("analyze", help="运行转供分析")
    a.add_argument("--case", required=True)
    a.add_argument("--out", default=None)
    a.add_argument("--no-dss", action="store_true", help="不保存生成的 DSS 脚本")
    a.set_defaults(func=cmd_analyze)

    s = sub.add_parser("status", help="引擎与模型状态")
    s.set_defaults(func=cmd_status)

    t = sub.add_parser("llm-test", help="测试本地大模型")
    t.set_defaults(func=cmd_llm_test)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
