# -*- coding: utf-8 -*-
"""本地 Web 服务：给桌面壳和浏览器共用的 API + 单页界面。

    python -m rs_agent.web --port 8793
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import __version__
from .llm_local import status as llm_status
from .opendss_engine import engine_info
from .pipeline import analyze
from .qa import answer as qa_answer

ROOT = Path(__file__).resolve().parents[1]
STATIC = Path(__file__).resolve().parent / "static"
RUNS = ROOT / "runs"

app = FastAPI(title="新型配电系统恢复智能体", version=__version__)


class AnalyzeReq(BaseModel):
    case: str | None = None
    out: str | None = None


class AskReq(BaseModel):
    run: str
    question: str
    allow_llm: bool = True


@app.get("/api/health")
def health():
    return {"ok": True, "version": __version__}


@app.get("/api/status")
def status():
    cases = sorted(p.name for p in (ROOT / "cases").iterdir() if p.is_dir()) if (ROOT / "cases").is_dir() else []
    runs = sorted(p.name for p in RUNS.iterdir() if p.is_dir()) if RUNS.is_dir() else []
    return {
        "agent_version": __version__,
        "engine": engine_info(),
        "llm": llm_status(),
        "cases": cases,
        "runs": runs,
        "root": str(ROOT),
    }


@app.post("/api/analyze")
def api_analyze(req: AnalyzeReq):
    case_dir = Path(req.case) if req.case else None
    if case_dir is None:
        raise HTTPException(400, "缺少算例")
    if not case_dir.is_absolute():
        case_dir = ROOT / "cases" / req.case
    case_dir = case_dir.resolve()
    if not (case_dir / "case.json").is_file():
        raise HTTPException(404, "算例目录缺少 case.json：%s" % case_dir)
    out = Path(req.out) if req.out else RUNS / (case_dir.name + "_latest")
    if not out.is_absolute():
        out = (RUNS / req.out).resolve()
    result = analyze(case_dir, out)
    return {"ok": True, "run": str(out), "summary": result["summary"], "result": result}


@app.get("/api/result")
def api_result(run: str):
    path = Path(run)
    if not path.is_absolute():
        path = RUNS / run
    f = path / "result.json"
    if not f.is_file():
        raise HTTPException(404, "没有找到结果：%s" % f)
    return JSONResponse(json.loads(f.read_text(encoding="utf-8")))


@app.post("/api/ask")
def api_ask(req: AskReq):
    path = Path(req.run)
    if not path.is_absolute():
        path = RUNS / req.run
    f = path / "result.json"
    if not f.is_file():
        raise HTTPException(404, "没有找到结果：%s" % f)
    result = json.loads(f.read_text(encoding="utf-8"))
    return qa_answer(req.question, result, allow_llm=req.allow_llm)


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=str(STATIC)), name="static")


def main(argv=None) -> int:
    import uvicorn

    p = argparse.ArgumentParser()
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=int(os.environ.get("RS_WEB_PORT", "8793")))
    args = p.parse_args(argv)
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
