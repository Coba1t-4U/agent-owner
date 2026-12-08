# -*- coding: utf-8 -*-
"""模型路由：本地 llama.cpp / OpenAI 兼容接口，配置持久化到 llm.json。

优先级：显式配置 → 环境变量 → 本地模型。
任何一路失败都返回结构化错误，由调用方决定降级（绝不静默换模型）。
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from . import llm_local

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "llm.json"

DEFAULT: dict[str, Any] = {
    "provider": "local",
    "base_url": "",
    "model": "",
    "api_key": "",
}

PROVIDERS = {
    "local": "本地模型（llama.cpp + Qwen2.5-3B）",
    "openai": "OpenAI 兼容接口（DeepSeek / 自建网关 / vLLM）",
}


def load_config() -> dict:
    cfg = dict(DEFAULT)
    if CONFIG_PATH.is_file():
        try:
            cfg.update(json.loads(CONFIG_PATH.read_text(encoding="utf-8")))
        except Exception:
            pass
    # 环境变量兜底（便于临时切换）
    if os.environ.get("RS_LLM_PROVIDER"):
        cfg["provider"] = os.environ["RS_LLM_PROVIDER"]
    if os.environ.get("DEEPSEEK_API_KEY") and cfg["provider"] == "openai" and not cfg.get("api_key"):
        cfg["api_key"] = os.environ["DEEPSEEK_API_KEY"]
    if os.environ.get("DEEPSEEK_BASE_URL") and not cfg.get("base_url"):
        cfg["base_url"] = os.environ["DEEPSEEK_BASE_URL"]
    if os.environ.get("DEEPSEEK_MODEL") and not cfg.get("model"):
        cfg["model"] = os.environ["DEEPSEEK_MODEL"]
    return cfg


def save_config(cfg: dict) -> None:
    keep = {k: cfg.get(k, DEFAULT[k]) for k in DEFAULT}
    CONFIG_PATH.write_text(json.dumps(keep, ensure_ascii=False, indent=2), encoding="utf-8")


def status() -> dict:
    cfg = load_config()
    provider = cfg.get("provider", "local")
    if provider == "openai":
        return {
            "provider": provider,
            "label": PROVIDERS[provider],
            "model": cfg.get("model") or "(未填)",
            "base_url": cfg.get("base_url") or "(未填)",
            "available": bool(cfg.get("api_key") and cfg.get("base_url") and cfg.get("model")),
            "detail": "已配置；未测试" if cfg.get("api_key") else "缺少 API Key",
        }
    st = llm_local.status()
    return {
        "provider": "local",
        "label": PROVIDERS["local"],
        "model": st["model"],
        "base_url": "http://127.0.0.1:%s" % st.get("port"),
        "available": st["available"],
        "detail": "模型资产已找到" if st["available"] else "未找到 llama-server 或模型文件",
    }


def _openai_chat(cfg: dict, question: str, context: str, timeout_s: int = 90) -> str | None:
    base = (cfg.get("base_url") or "").rstrip("/")
    if not base:
        return None
    url = base + "/chat/completions"
    payload = json.dumps({
        "model": cfg.get("model"),
        "messages": [
            {"role": "system", "content": llm_local.SYSTEM_PROMPT},
            {"role": "user", "content": "事实上下文：\n" + context + "\n\n问题：" + question},
        ],
        "temperature": 0.2,
        "max_tokens": 700,
        "stream": False,
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={
        "Content-Type": "application/json",
        "Authorization": "Bearer " + (cfg.get("api_key") or ""),
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as r:
            body = json.loads(r.read().decode("utf-8", "ignore"))
        return body["choices"][0]["message"]["content"].strip()
    except (urllib.error.URLError, KeyError, TimeoutError, OSError, json.JSONDecodeError):
        return None


def chat(question: str, context: str, cfg: dict | None = None) -> dict:
    """返回 {text, source, error}；text=None 表示不可用。"""
    cfg = cfg or load_config()
    provider = cfg.get("provider", "local")
    if provider == "openai":
        text = _openai_chat(cfg, question, context)
        if text:
            return {"text": text, "source": "openai", "model": cfg.get("model"), "error": None}
        local = llm_local.chat(question, context)
        if local:
            return {"text": local, "source": "local-fallback", "model": llm_local.MODEL_NAME,
                    "error": "在线接口调用失败，已退回本地模型"}
        return {"text": None, "source": "none", "model": None, "error": "在线接口与本地模型均不可用"}
    text = llm_local.chat(question, context)
    if text:
        return {"text": text, "source": "local", "model": llm_local.MODEL_NAME, "error": None}
    return {"text": None, "source": "none", "model": None, "error": "本地模型不可用"}


def test_connection(cfg: dict | None = None) -> dict:
    cfg = cfg or load_config()
    res = chat("用一句话确认你已就绪。", "这是连通性测试，不需要专业内容。", cfg)
    return {"ok": bool(res["text"]), "source": res["source"], "model": res["model"],
            "answer": res["text"], "error": res["error"]}
