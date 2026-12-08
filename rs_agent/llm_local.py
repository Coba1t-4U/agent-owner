# -*- coding: utf-8 -*-
"""本地大模型接入：llama.cpp llama-server + Qwen2.5-3B-Instruct（Q4_K_M）。

复用配网承载力智能体已部署的本地模型资产：
    <llm>/engine/llama-server.exe
    <llm>/model/Qwen2.5-3B-Instruct-q4_k_m.gguf

设计原则与承载力智能体一致：
* 只做「规则回答不了时的补充」，不替代确定性计算；
* 数字只允许复述工具/产物中的值，不得推算；
* 模型不可用（文件缺失、端口占用、超时）时返回 None，调用方降级，不报错。
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Optional

PORT_START = 8391
MODEL_NAME = "Qwen2.5-3B-Instruct-q4_k_m.gguf"

SYSTEM_PROMPT = (
    "你是配电网故障转供分析助手。回答必须遵守：\n"
    "1) 只依据给定的事实上下文，不得编造数字、标准号、条款号或设备名；\n"
    "2) 上下文没有的信息，直接说“本次运行没有这项数据”，不要推测；\n"
    "3) 用中文回答，控制在 250 字以内；\n"
    "4) 提到恢复容量、电压、电流时，必须原样引用上下文中的数值与单位；\n"
    "5) 不得把“条件候选”说成“可以执行”，也不得给出任何现场操作指令。"
)

_proc: Optional[subprocess.Popen] = None
_port: Optional[int] = None


def _base_dirs() -> list[Path]:
    out: list[Path] = []
    if getattr(sys, "frozen", False):
        out.append(Path(sys.executable).resolve().parent / "llm")
    here = Path(__file__).resolve()
    for parent in here.parents:
        out.append(parent / "llm")
        out.append(parent / "staging" / "llm")
    # 复用承载力智能体已部署的模型资产
    home = Path(os.environ.get("USERPROFILE", str(Path.home())))
    out.append(home / "Documents" / "deepseek-harness" / "default-workspace"
               / "hc_agent_project" / "staging" / "llm")
    return out


def find_assets() -> Optional[tuple[Path, Path]]:
    for base in _base_dirs():
        exe = base / "engine" / "llama-server.exe"
        model = base / "model" / MODEL_NAME
        if exe.is_file() and model.is_file():
            return exe, model
    return None


def _port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) != 0


def _healthy(port: int) -> bool:
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/health" % port, timeout=2) as r:
            body = json.loads(r.read().decode("utf-8", "ignore") or "{}")
            return str(body.get("status", "")).lower() == "ok"
    except Exception:
        return False


def start(timeout_s: int = 120) -> Optional[int]:
    global _proc, _port
    if _port and _healthy(_port):
        return _port
    assets = find_assets()
    if assets is None:
        return None
    exe, model = assets
    for port in range(PORT_START, PORT_START + 20):
        if not _port_free(port):
            continue
        try:
            env = dict(os.environ)
            env.setdefault("LLAMA_LOG_LEVEL", "error")
            _proc = subprocess.Popen(
                [str(exe), "-m", str(model), "-c", "8192", "--port", str(port),
                 "-t", str(max(2, (os.cpu_count() or 4) // 2))],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except Exception:
            return None
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            if _healthy(port):
                _port = port
                return port
            if _proc.poll() is not None:
                break
            time.sleep(1.0)
        try:
            _proc.kill()
        except Exception:
            pass
        _proc = None
    return None


def stop() -> None:
    global _proc, _port
    if _proc is not None:
        try:
            _proc.kill()
        except Exception:
            pass
    _proc, _port = None, None


def status() -> dict:
    assets = find_assets()
    return {
        "available": assets is not None,
        "model": MODEL_NAME,
        "engine": "llama.cpp llama-server",
        "port": _port,
        "assets": [str(assets[0]), str(assets[1])] if assets else [],
    }


def chat(question: str, context: str, timeout_s: int = 90) -> Optional[str]:
    """调用本地模型；不可用时返回 None（调用方负责降级说明）。"""
    port = start()
    if not port:
        return None
    payload = json.dumps({
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": "事实上下文：\n" + context + "\n\n问题：" + question},
        ],
        "temperature": 0.2,
        "max_tokens": 512,
        "stream": False,
    }).encode("utf-8")
    req = urllib.request.Request(
        "http://127.0.0.1:%d/v1/chat/completions" % port,
        data=payload, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as r:
            body = json.loads(r.read().decode("utf-8", "ignore"))
        return body["choices"][0]["message"]["content"].strip()
    except (urllib.error.URLError, KeyError, TimeoutError, OSError):
        return None
