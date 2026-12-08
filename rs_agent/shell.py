# -*- coding: utf-8 -*-
"""桌面壳：直接承载 DSH 的 Web 界面（与参考应用同一套页面）。

    python -m rs_agent.shell

流程：
  1. 用 DSH 源码树启动 web facade，加载 restore-ui.patch.yml（品牌 + 领域工具）；
  2. 从启动输出里取带 token 的 URL；
  3. 用 Edge 的 --app 模式打开一个无地址栏窗口，看起来就是独立客户端。

Tk 客户端仍保留：python -m rs_agent.desktop
"""
from __future__ import annotations

import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DSH = Path(r"C:\Users\Chen\Desktop\配网承载力智能体\配网承载力智能体Agent\deepseek-harness")
PATCH = ROOT / "app" / "restore-ui.patch.yml"
PORT = int(os.environ.get("RS_WEB_PORT", "8899"))

EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def _free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) != 0


def pick_port(start: int) -> int:
    """8899 起找一个空闲端口，避免与上一次未退出的服务冲突。"""
    for port in range(start, start + 20):
        if _free(port):
            return port
    raise SystemExit("8899-8918 端口全部被占用")


def _healthy(url: str) -> bool:
    """无 token 的根路径会返回 401，这同样说明服务已就绪。"""
    base = url.split("/?")[0] + "/"
    try:
        with urllib.request.urlopen(base, timeout=2) as r:
            return r.status == 200
    except urllib.error.HTTPError as exc:
        return exc.code in (401, 403)
    except Exception:
        return False


def find_dsh() -> Path:
    env = os.environ.get("RS_DSH_ROOT")
    if env and Path(env).is_dir():
        return Path(env)
    if DEFAULT_DSH.is_dir():
        return DEFAULT_DSH
    raise SystemExit("找不到 DSH 源码树，请设置环境变量 RS_DSH_ROOT 指向 deepseek-harness 目录")


def wait_ready(url: str, timeout_s: float = 60) -> bool:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        if _healthy(url):
            return True
        time.sleep(0.5)
    return False


def edge_path() -> str:
    for p in EDGE_CANDIDATES:
        if Path(p).is_file():
            return p
    found = shutil.which("msedge")
    if found:
        return found
    raise SystemExit("找不到 Microsoft Edge")


def main(argv=None) -> int:
    dsh = find_dsh()
    if not (dsh / "apps" / "cli" / "lib" / "bin.js").is_file():
        raise SystemExit("DSH 未构建：%s 下缺少 apps/cli/lib/bin.js" % dsh)
    if not PATCH.is_file():
        raise SystemExit("缺少 patch：%s" % PATCH)

    python = sys.executable
    env = dict(os.environ)
    env["RS_PYTHON"] = python
    env["RS_PROJECT"] = str(ROOT)
    env["PYTHONIOENCODING"] = "utf-8"

    node = shutil.which("node") or r"C:\Program Files\nodejs\node.exe"
    port = pick_port(PORT)
    cmd = [node, str(dsh / "apps" / "cli" / "lib" / "bin.js"),
           "--profile", "web", "--patch", str(PATCH),
           "--no-open", "--port", str(port)]

    proc = subprocess.Popen(
        cmd, cwd=str(dsh), env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="ignore",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )

    url = None
    deadline = time.time() + 90
    while time.time() < deadline:
        line = proc.stdout.readline() if proc.stdout else ""
        if not line:
            if proc.poll() is not None:
                break
            continue
        m = re.search(r"(http://127\.0\.0\.1:\d+/\?token=[\w\-]+)", line)
        if m:
            url = m.group(1)
            break

    if not url:
        proc.kill()
        raise SystemExit("DSH 未输出带 token 的地址，启动失败（可先手动运行 dsh web 排查）")
    if not wait_ready(url):
        proc.kill()
        raise SystemExit("DSH 服务未就绪：%s" % url)

    profile = Path(os.environ.get("TEMP", ".")) / "rs-shell-edge"
    subprocess.Popen([
        edge_path(), "--app=" + url,
        "--window-size=1440,920",
        "--user-data-dir=" + str(profile),
        "--no-first-run", "--no-default-browser-check",
    ], creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    # 壳进程存活直到 DSH 退出
    try:
        return proc.wait()
    except KeyboardInterrupt:
        proc.kill()
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
