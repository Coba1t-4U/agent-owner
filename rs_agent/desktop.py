# -*- coding: utf-8 -*-
"""原生桌面客户端（Tk）：对齐「配电网供电可靠性智能体」的界面形态。

    python -m rs_agent.desktop

布局：左侧品牌与导航（新会话 / 算例 / 校核明细 / 证据问答），右侧欢迎页与结果页。
不依赖浏览器引擎，双击即用。
"""
from __future__ import annotations

import json
import queue
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from . import __version__
from . import kb as kbmod
from . import llm
from .llm_local import status as llm_status
from .opendss_engine import engine_info
from .pipeline import analyze
from .qa import answer as qa_answer

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "cases"
RUNS = ROOT / "runs"

BG = "#0d0e10"
SIDE = "#111214"
PANEL = "#17181b"
PANEL2 = "#1e2024"
LINE = "#2a2d33"
TXT = "#e8eaed"
DIM = "#8b9099"
DIM2 = "#6b7078"
ACCENT = "#22a34a"
AMBER = "#f0a020"
RED = "#e05a4f"
BLUE = "#3b82f6"
FONT = ("Microsoft YaHei UI", 9)
FONT_S = ("Microsoft YaHei UI", 8)
FONT_M = ("Microsoft YaHei UI", 10)
FONT_L = ("Microsoft YaHei UI", 15, "bold")


def round_rect(cv: tk.Canvas, x1, y1, x2, y2, r, **kw):
    """用平滑多边形近似圆角矩形。"""
    pts = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return cv.create_polygon(pts, smooth=True, **kw)


def draw_bolt(cv: tk.Canvas, cx: float, cy: float, size: float, color="#ffffff"):
    """白色闪电。"""
    s = size
    pts = [
        cx + 0.10 * s, cy - 0.42 * s,
        cx - 0.22 * s, cy + 0.05 * s,
        cx - 0.02 * s, cy + 0.05 * s,
        cx - 0.11 * s, cy + 0.42 * s,
        cx + 0.24 * s, cy - 0.04 * s,
        cx + 0.03 * s, cy - 0.04 * s,
    ]
    return cv.create_polygon(pts, fill=color, outline="")


ICON_PATH = ROOT / "app" / "assets" / "icon.png"


def brand_photo(px: int):
    """按目标像素加载品牌图标（源图 128px）。"""
    try:
        img = tk.PhotoImage(file=str(ICON_PATH))
        factor = max(1, round(128 / px))
        return img.subsample(factor, factor) if factor > 1 else img
    except Exception:
        return None


def brand_icon(parent, size: int, bg: str) -> tk.Canvas:
    cv = tk.Canvas(parent, width=size, height=size, bg=bg, highlightthickness=0, bd=0)
    pad = size * 0.06
    round_rect(cv, pad, pad, size - pad, size - pad, size * 0.26, fill=ACCENT, outline="")
    draw_bolt(cv, size / 2, size / 2, size * 0.58)
    return cv


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("新型配电系统恢复智能体 · 故障转供")
        self.geometry("1180x740")
        self.minsize(1000, 640)
        self.configure(bg=BG)
        try:
            self._app_icon = brand_photo(128)
            if self._app_icon:
                self.iconphoto(True, self._app_icon)
        except Exception:
            pass

        self.cases: list[str] = []
        self.selected: str | None = None
        self.run_dir: Path | None = None
        self.result: dict | None = None
        self.nav: dict[str, tk.Label] = {}
        self.active = "home"
        self.q: "queue.Queue[tuple[str, object]]" = queue.Queue()

        self._style()
        self._build_sidebar()
        self._build_main()
        self._load_cases()
        self.show_home()
        self.after(120, self._drain)

    # ---------- 基础 ----------
    def _style(self) -> None:
        st = ttk.Style(self)
        try:
            st.theme_use("clam")
        except tk.TclError:
            pass
        st.configure(".", background=BG, foreground=TXT, font=FONT)
        st.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=TXT,
                     rowheight=30, borderwidth=0, font=FONT)
        st.configure("Treeview.Heading", background=PANEL2, foreground=DIM, borderwidth=0,
                     font=FONT_S)
        st.map("Treeview", background=[("selected", "#1d3a5c")])
        # 去掉 clam 主题给 Treeview 画的白色边框
        st.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        # 下拉框深色（clam 默认白底）
        st.configure("TCombobox", fieldbackground=PANEL2, background=PANEL2, foreground=TXT,
                     arrowcolor=DIM, bordercolor=LINE, lightcolor=PANEL2, darkcolor=PANEL2,
                     selectbackground=PANEL2, selectforeground=TXT, insertcolor=TXT)
        st.map("TCombobox",
               fieldbackground=[("readonly", PANEL2)],
               foreground=[("readonly", TXT)],
               background=[("readonly", PANEL2)],
               arrowcolor=[("active", TXT)])
        self.option_add("*TCombobox*Listbox.background", PANEL2)
        self.option_add("*TCombobox*Listbox.foreground", TXT)
        self.option_add("*TCombobox*Listbox.selectBackground", "#1d3a5c")
        self.option_add("*TCombobox*Listbox.selectForeground", TXT)

    def _build_sidebar(self) -> None:
        side = tk.Frame(self, bg=SIDE, width=268)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        head = tk.Frame(side, bg=SIDE)
        head.pack(fill="x", padx=14, pady=(16, 10))
        self._head_icon = brand_photo(26)
        if self._head_icon:
            tk.Label(head, image=self._head_icon, bg=SIDE).pack(side="left")
        else:
            brand_icon(head, 26, SIDE).pack(side="left")
        tk.Label(head, text="新型配电系统恢复智能体", bg=SIDE, fg=TXT,
                 font=("Microsoft YaHei UI", 10, "bold"), anchor="w").pack(side="left", padx=(8, 0))

        # 新建分析（圆角主按钮）
        btn_cv = tk.Canvas(side, height=38, bg=SIDE, highlightthickness=0, bd=0)
        btn_cv.pack(fill="x", padx=14, pady=(4, 14))
        self._primary_btn(btn_cv, "⊙   新会话", self._new)

        for key, icon, label in [("plugin", "◈", "插件"), ("library", "▤", "库"),
                                 ("tasks", "◫", "任务与结果"), ("skills", "✧", "技能"),
                                 ("settings", "⚙", "设置"), ("auto", "◷", "自动化任务"),
                                 ("more", "…", "更多")]:
            row = tk.Frame(side, bg=SIDE, height=34)
            row.pack(fill="x", padx=8)
            row.pack_propagate(False)
            lbl = tk.Label(row, text="  %s   %s" % (icon, label), bg=SIDE, fg=DIM, anchor="w",
                           font=FONT_M, padx=8)
            lbl.pack(fill="both", expand=True)
            lbl.bind("<Button-1>", lambda e, k=key: self._nav(k))
            lbl.bind("<Enter>", lambda e, w=lbl: w.configure(bg=PANEL, fg=TXT))
            lbl.bind("<Leave>", lambda e, w=lbl, k=key: w.configure(bg=SIDE, fg=TXT if k == self.active else DIM))
            self.nav[key] = lbl

        tk.Frame(side, bg=SIDE).pack(fill="both", expand=True)

        tk.Label(side, text="工作区", bg=SIDE, fg=DIM2, font=FONT_S, anchor="w").pack(fill="x", padx=18)
        self.case_list = tk.Listbox(side, bg=SIDE, fg=DIM, selectbackground=PANEL2,
                                    selectforeground=TXT, borderwidth=0, highlightthickness=0,
                                    font=FONT, activestyle="none", height=6)
        self.case_list.pack(fill="x", padx=8, pady=(4, 8))
        self.case_list.bind("<<ListboxSelect>>", self._on_case)

        foot = tk.Frame(side, bg=SIDE)
        foot.pack(fill="x", pady=(0, 12), padx=14)
        self.engine_lbl = tk.Label(foot, text="", bg=SIDE, fg=DIM2, justify="left",
                                   anchor="w", font=FONT_S)
        self.engine_lbl.pack(fill="x")

    def _primary_btn(self, cv: tk.Canvas, text: str, cmd) -> None:
        cv.bind("<Configure>", lambda e: self._draw_btn(cv, text))
        cv.bind("<Button-1>", lambda e: cmd())
        cv.bind("<Enter>", lambda e: cv.configure(cursor="hand2"))
        self.after(60, lambda: self._draw_btn(cv, text))

    def _draw_btn(self, cv: tk.Canvas, text: str) -> None:
        cv.delete("all")
        w = cv.winfo_width() or 240
        round_rect(cv, 1, 1, w - 1, 37, 10, fill="#202227", outline=LINE)
        cv.create_text(w / 2, 19, text=text, fill=TXT, font=FONT_M)

    def _build_main(self) -> None:
        self.main = tk.Frame(self, bg=BG)
        self.main.pack(side="left", fill="both", expand=True)
        self.view = tk.Frame(self.main, bg=BG)
        self.view.pack(fill="both", expand=True)

    # ---------- 视图 ----------
    def _clear(self) -> None:
        for w in self.view.winfo_children():
            w.destroy()

    def show_home(self) -> None:
        self.active = "home"
        self._clear()
        box = tk.Frame(self.view, bg=BG)
        box.place(relx=0.5, rely=0.42, anchor="center")

        self._hero_icon = brand_photo(64)
        if self._hero_icon:
            tk.Label(box, image=self._hero_icon, bg=BG).pack()
        else:
            brand_icon(box, 64, BG).pack()

        row = tk.Frame(box, bg=BG)
        row.pack(pady=(18, 0))
        tk.Label(row, text="开始一次配电系统恢复分析", bg=BG, fg=TXT, font=FONT_L).pack(side="left")
        badge = tk.Label(row, text="预览版", bg="#23262c", fg=DIM, font=FONT_S, padx=8, pady=2)
        badge.pack(side="left", padx=(10, 0))

        # 组合框（圆角）：算例 + 模型 + 知识库
        comp = tk.Canvas(box, width=660, height=150, bg=BG, highlightthickness=0, bd=0)
        comp.pack(pady=(26, 0))
        round_rect(comp, 1, 1, 659, 149, 18, fill=PANEL, outline=LINE)
        comp.create_text(22, 24, text="描述你想要的恢复任务：断面 → 隔离 → 候选 → 三相校核 → 证据",
                         fill=DIM2, anchor="w", font=FONT)

        def combo(parent, var, values, width):
            cb = ttk.Combobox(parent, textvariable=var, values=values, state="readonly",
                              width=width, font=FONT)
            return cb

        self.case_var = tk.StringVar(value=(self.selected or (self.cases[0] if self.cases else "（无算例）")))
        case_cb = combo(comp, self.case_var, self.cases or ["（无算例）"], 22)
        comp.create_window(20, 62, window=case_cb, anchor="w", width=250, height=30)

        self.kb_var = tk.StringVar(value=self._kb_choice_label())
        kb_cb = combo(comp, self.kb_var, self._kb_choices(), 16)
        comp.create_window(20, 108, window=kb_cb, anchor="w", width=200, height=28)

        self.model_var = tk.StringVar(value=self._model_choice_label())
        model_cb = combo(comp, self.model_var, self._model_choices(), 18)
        comp.create_window(232, 108, window=model_cb, anchor="w", width=220, height=28)

        go = tk.Canvas(comp, width=120, height=34, bg=PANEL, highlightthickness=0, bd=0)
        round_rect(go, 1, 1, 119, 33, 9, fill=ACCENT, outline="")
        go.create_text(60, 17, text="开始分析", fill="#04140a", font=("Microsoft YaHei UI", 9, "bold"))
        go.bind("<Button-1>", lambda e: self._start())
        comp.create_window(630, 100, window=go, anchor="e", width=120, height=34)

        tip = ("失电母线将根据故障断面自动识别；候选排序按重要负荷优先，"
               "保护定值缺失时结论为条件候选。")
        tk.Label(box, text=tip, bg=BG, fg=DIM2, font=FONT_S).pack(pady=(16, 0))

        st = llm.status()
        mrow = tk.Frame(box, bg=BG)
        mrow.pack(pady=(10, 0))
        tk.Label(mrow, text="模型：%s" % st["label"], bg=BG, fg=DIM2, font=FONT_S).pack(side="left")
        link = tk.Label(mrow, text="更换", bg=BG, fg=BLUE, font=FONT_S, cursor="hand2")
        link.pack(side="left", padx=(8, 0))
        link.bind("<Button-1>", lambda e: self._nav("settings"))

    def show_results(self) -> None:
        self.active = "detail"
        self._clear()
        r = self.result
        s = r["summary"]
        snap = r["snapshot"]

        top = tk.Frame(self.view, bg=BG)
        top.pack(fill="x", padx=22, pady=(18, 10))
        tk.Label(top, text="分析结果", bg=BG, fg=TXT, font=("Microsoft YaHei UI", 12, "bold")).pack(side="left")
        tk.Label(top, text="   " + r["case"]["name"], bg=BG, fg=DIM2, font=FONT_S).pack(side="left")
        tk.Label(top, text=_concl_text(s["conclusion"]), bg=BG, fg=_concl_color(s["conclusion"]),
                 font=("Microsoft YaHei UI", 11, "bold")).pack(side="right")

        kpi = tk.Frame(self.view, bg=BG)
        kpi.pack(fill="x", padx=22)
        for i, (label, val) in enumerate([
            ("失电母线", str(len(snap["dead_buses"]))),
            ("候选方案", str(s["candidate_count"])),
            ("可恢复负荷", "%d kW" % round(s["restored_load_kw"])),
        ]):
            card = tk.Frame(kpi, bg=PANEL)
            card.grid(row=0, column=i, sticky="nsew", padx=(0, 10))
            kpi.columnconfigure(i, weight=1)
            tk.Label(card, text=label, bg=PANEL, fg=DIM, font=FONT_S, anchor="w").pack(fill="x", padx=14, pady=(10, 0))
            tk.Label(card, text=val, bg=PANEL, fg=TXT, font=("Microsoft YaHei UI", 16, "bold"),
                     anchor="w").pack(fill="x", padx=14, pady=(0, 10))

        body = tk.Frame(self.view, bg=BG)
        body.pack(fill="both", expand=True, padx=22, pady=(14, 0))

        left = tk.Frame(body, bg=PANEL)
        left.pack(side="left", fill="both", expand=True)
        tk.Label(left, text="转供候选", bg=PANEL, fg=DIM, font=FONT_S, anchor="w").pack(fill="x", padx=14, pady=(12, 6))
        cols = ("id", "tie", "load", "ess", "concl")
        self.tree = ttk.Treeview(left, columns=cols, show="headings", height=9)
        for c, (t, w) in {"id": ("候选", 80), "tie": ("联络", 90), "load": ("恢复 kW", 110),
                          "ess": ("重要 kW", 110), "concl": ("结论", 130)}.items():
            self.tree.heading(c, text=t, anchor="w")
            self.tree.column(c, width=w, anchor="w", stretch=True)
        self.tree.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.tree.bind("<<TreeviewSelect>>", self._on_cand)
        for c in r["candidates"]:
            self.tree.insert("", "end", iid=c["id"], values=(
                c["id"], c["tie_id"], "%.0f" % c["restored_load_kw"],
                "%.0f" % c["restored_essential_kw"], c["conclusion"]))
        if r["candidates"]:
            self.tree.selection_set(r["candidates"][0]["id"])

        right = tk.Frame(body, bg=PANEL, width=400)
        right.pack(side="left", fill="both", padx=(12, 0))
        right.pack_propagate(False)
        tk.Label(right, text="校核明细", bg=PANEL, fg=DIM, font=FONT_S, anchor="w").pack(fill="x", padx=14, pady=(12, 6))
        self.detail = tk.Text(right, bg=PANEL, fg=TXT, borderwidth=0, highlightthickness=0,
                              font=FONT, wrap="word", padx=14, pady=4)
        self.detail.pack(fill="both", expand=True, padx=2, pady=(0, 8))
        for tag, color in [("pass", "#86efac"), ("violation", "#fca5a5"),
                           ("not_evaluated", AMBER), ("dim", DIM), ("head", "#c7d6ec")]:
            self.detail.tag_configure(tag, foreground=color)
        self.detail.configure(state="disabled")

        ask = tk.Frame(self.view, bg=BG)
        ask.pack(fill="x", padx=22, pady=(12, 16))
        tk.Label(ask, text="证据问答（本地模型 Qwen2.5-3B）", bg=BG, fg=DIM, font=FONT_S, anchor="w").pack(fill="x")
        row = tk.Frame(ask, bg=BG)
        row.pack(fill="x", pady=(6, 0))
        self.entry = tk.Entry(row, bg=PANEL, fg=TXT, insertbackground=TXT, borderwidth=0,
                              highlightthickness=1, highlightbackground=LINE, highlightcolor=LINE,
                              font=FONT)
        self.entry.pack(side="left", fill="x", expand=True, ipady=7)
        self.entry.bind("<Return>", lambda e: self._ask())
        qbtn = tk.Canvas(row, width=84, height=34, bg=BG, highlightthickness=0, bd=0)
        round_rect(qbtn, 1, 1, 83, 33, 9, fill="#2a2d33", outline=LINE)
        qbtn.create_text(42, 17, text="提问", fill=TXT, font=FONT)
        qbtn.bind("<Button-1>", lambda e: self._ask())
        qbtn.pack(side="left", padx=(10, 0))
        self.answer = tk.Label(ask, text="", bg=BG, fg=DIM, justify="left", anchor="w",
                               wraplength=900, font=FONT)
        self.answer.pack(fill="x", pady=(8, 0))

        if r["candidates"]:
            self._show_detail(r["candidates"][0])

    def _nav(self, key: str) -> None:
        for k, lbl in self.nav.items():
            lbl.configure(bg=SIDE, fg=TXT if k == key else DIM)
        if key == "library":
            self._show_library()
        elif key == "tasks":
            self._show_tasks()
        elif key == "skills":
            self._show_skills()
        elif key == "settings":
            self._show_settings()
        elif key in ("plugin", "auto", "more"):
            self._show_placeholder(key)

    # ---------- 库 / 任务与结果 / 技能 / 占位 ----------
    def _page_head(self, title: str, desc: str = "") -> tk.Frame:
        box = tk.Frame(self.view, bg=BG)
        box.pack(fill="both", expand=True, padx=22, pady=16)
        tk.Label(box, text=title, bg=BG, fg=TXT, font=("Microsoft YaHei UI", 12, "bold")).pack(anchor="w")
        if desc:
            tk.Label(box, text=desc, bg=BG, fg=DIM2, font=FONT_S, anchor="w").pack(fill="x", pady=(4, 10))
        return box

    def _show_library(self) -> None:
        self.active = "library"
        self._clear()
        box = self._page_head("库", "本机算例与知识库文档")
        left = tk.Frame(box, bg=PANEL)
        left.pack(side="left", fill="both", expand=True)
        tk.Label(left, text="算例", bg=PANEL, fg=DIM, font=FONT_S, anchor="w").pack(fill="x", padx=14, pady=(12, 4))
        for name in self.cases:
            row = tk.Frame(left, bg=PANEL)
            row.pack(fill="x", padx=10, pady=2)
            lbl = tk.Label(row, text="  ▤  %s" % name, bg=PANEL2, fg=TXT, font=FONT, anchor="w", padx=6, pady=8)
            lbl.pack(fill="x")
            lbl.bind("<Button-1>", lambda e, n=name: self._pick_case(n))
            lbl.bind("<Enter>", lambda e, w=lbl: w.configure(bg="#242830"))
            lbl.bind("<Leave>", lambda e, w=lbl: w.configure(bg=PANEL2))

        right = tk.Frame(box, bg=PANEL, width=420)
        right.pack(side="left", fill="both", padx=(12, 0))
        right.pack_propagate(False)
        st = kbmod.stats()
        tk.Label(right, text="知识库", bg=PANEL, fg=DIM, font=FONT_S, anchor="w").pack(fill="x", padx=14, pady=(12, 4))
        tk.Label(right, text="%d 个文档 / %d 个片段" % (st["docs"], st["chunks"]),
                 bg=PANEL, fg=TXT, font=FONT, anchor="w").pack(fill="x", padx=14)
        docs = kbmod.list_docs()
        lb = tk.Listbox(right, bg=PANEL2, fg=TXT, selectbackground="#1d3a5c",
                        borderwidth=0, highlightthickness=0, font=FONT, activestyle="none")
        lb.pack(fill="both", expand=True, padx=14, pady=(8, 12))
        for d in docs:
            lb.insert("end", "  %s（%d 段）" % (d["title"], d["chunks"]))
        if not docs:
            lb.insert("end", "  （空，可在「设置 → 知识库」里添加）")

    def _pick_case(self, name: str) -> None:
        self.selected = name
        try:
            idx = self.cases.index(name)
            self.case_list.selection_clear(0, "end")
            self.case_list.selection_set(idx)
        except ValueError:
            pass
        self.show_home()

    def _show_tasks(self) -> None:
        self.active = "tasks"
        self._clear()
        box = self._page_head("任务与结果", "本机历史运行，双击查看候选与门禁")
        cols = ("time", "case", "concl", "cand", "load")
        tree = ttk.Treeview(box, columns=cols, show="headings", height=14)
        for c, (t, w) in {"time": ("时间", 150), "case": ("算例", 240), "concl": ("结论", 130),
                          "cand": ("候选", 70), "load": ("恢复 kW", 90)}.items():
            tree.heading(c, text=t, anchor="w")
            tree.column(c, width=w, anchor="w", stretch=True)
        tree.pack(fill="both", expand=True)

        rows = []
        if RUNS.is_dir():
            for d in sorted(RUNS.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
                f = d / "result.json"
                if not f.is_file():
                    continue
                try:
                    r = json.loads(f.read_text(encoding="utf-8"))
                    s = r["summary"]
                    rows.append((d, r, d.stat().st_mtime))
                    tree.insert("", "end", iid=str(d), values=(
                        datetime.fromtimestamp(d.stat().st_mtime).strftime("%m-%d %H:%M"),
                        r["case"]["name"][:22], _concl_text(s["conclusion"]),
                        s.get("candidate_count", 0), "%.0f" % s.get("restored_load_kw", 0)))
                except Exception:
                    continue

        def open_row(_evt=None):
            sel = tree.selection()
            if not sel:
                return
            path = Path(sel[0])
            f = path / "result.json"
            if f.is_file():
                self.result = json.loads(f.read_text(encoding="utf-8"))
                self.run_dir = path
                self.show_results()

        tree.bind("<Double-1>", open_row)
        if not rows:
            tk.Label(box, text="还没有运行记录。回到首页点「开始分析」即可产生一条。",
                     bg=BG, fg=DIM2, font=FONT_S).pack(pady=(8, 0))

    def _show_skills(self) -> None:
        self.active = "skills"
        self._clear()
        box = self._page_head("技能", "能力边界：哪些已实现，哪些只是设计文档里的规划")
        skills = [
            ("RS-STATE 断面治理", "已实现", "读模型/断面/故障/许可，冻结 state_id"),
            ("RS-ISOLATE 隔离核查", "已实现", "G1：故障支路断开 + 反送路径 + 必须断开项"),
            ("RS-PLAN 候选搜索", "已实现（枚举）", "单联络枚举 + 环网/多源校验；MILP 未实现"),
            ("RS-POWER 三相校核", "已实现", "OpenDSS 三相潮流：电压、载流、损耗"),
            ("RS-PROTECT 保护校核", "未实现", "缺定值组/短路参数，G3 恒为 not_evaluated"),
            ("RS-DYNAMIC 动态验证", "未实现", "无动态模型"),
            ("RS-RESOURCE 源储荷", "未实现", "储能 SOC/CLPU 未接入"),
            ("RS-REPORT 报告与证据", "已实现（简版）", "result.json + report.md"),
        ]
        colors = {"已实现": ACCENT, "已实现（枚举）": ACCENT, "已实现（简版）": ACCENT,
                  "未实现": RED}
        for name, status, desc in skills:
            row = tk.Frame(box, bg=PANEL)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=name, bg=PANEL, fg=TXT, font=FONT, anchor="w", width=26).pack(side="left", padx=12, pady=9)
            tk.Label(row, text=status, bg=PANEL, fg=colors.get(status, DIM), font=FONT_S,
                     anchor="w", width=14).pack(side="left")
            tk.Label(row, text=desc, bg=PANEL, fg=DIM2, font=FONT_S, anchor="w").pack(side="left")

    def _show_placeholder(self, key: str) -> None:
        titles = {"plugin": ("插件", "插件市场与安装在当前版本未接入。"),
                  "auto": ("自动化任务", "定时任务与后台自动化在当前版本未接入。"),
                  "more": ("更多", "更多设置尚未实现。")}
        title, desc = titles.get(key, (key, ""))
        box = self._page_head(title, desc)
        tk.Label(box, text="这一项在参考应用里是它自研的业务面板；本版本还没有对应实现。",
                 bg=BG, fg=DIM, font=FONT).pack(anchor="w", pady=(4, 0))

    def _show_settings(self) -> None:
        self._clear()
        self.active = "settings"
        box = tk.Frame(self.view, bg=BG)
        box.pack(fill="both", expand=True, padx=22, pady=16)
        tk.Label(box, text="设置", bg=BG, fg=TXT, font=("Microsoft YaHei UI", 12, "bold")).pack(anchor="w", pady=(0, 10))

        # ---- 模型 ----
        m = tk.Frame(box, bg=PANEL)
        m.pack(fill="x", pady=(0, 12))
        tk.Label(m, text="模型", bg=PANEL, fg="#c7d6ec", font=FONT_M, anchor="w").pack(fill="x", padx=14, pady=(12, 4))

        cfg = llm.load_config()
        self.cfg_provider = tk.StringVar(value=cfg.get("provider", "local"))
        self.cfg_model = tk.StringVar(value=cfg.get("model", ""))
        self.cfg_base = tk.StringVar(value=cfg.get("base_url", ""))
        self.cfg_key = tk.StringVar(value=cfg.get("api_key", ""))

        grid = tk.Frame(m, bg=PANEL)
        grid.pack(fill="x", padx=14, pady=(0, 6))
        tk.Label(grid, text="提供方", bg=PANEL, fg=DIM, font=FONT_S, width=8, anchor="w").grid(row=0, column=0, sticky="w", pady=4)
        prov = ttk.Combobox(grid, textvariable=self.cfg_provider, state="readonly", width=44,
                            values=["local", "openai"], font=FONT)
        prov.grid(row=0, column=1, sticky="w", pady=4)
        tk.Label(grid, text="本地=llama.cpp；openai=任意 OpenAI 兼容接口（DeepSeek、vLLM、自建网关）",
                 bg=PANEL, fg=DIM2, font=FONT_S).grid(row=0, column=2, sticky="w", padx=10)

        def field(row: int, label: str, var: tk.StringVar, show: str | None = None):
            tk.Label(grid, text=label, bg=PANEL, fg=DIM, font=FONT_S, width=8, anchor="w").grid(row=row, column=0, sticky="w", pady=4)
            ent = tk.Entry(grid, textvariable=var, bg=PANEL2, fg=TXT, insertbackground=TXT,
                           borderwidth=0, highlightthickness=1, highlightbackground=LINE,
                           highlightcolor=LINE, font=FONT, width=44, show=show or "")
            ent.grid(row=row, column=1, sticky="w", pady=4, ipady=3)
            return ent

        field(1, "模型名", self.cfg_model)
        field(2, "Base URL", self.cfg_base)
        field(3, "API Key", self.cfg_key, show="•")

        bar = tk.Frame(m, bg=PANEL)
        bar.pack(fill="x", padx=14, pady=(4, 12))
        tk.Button(bar, text="保存", command=self._save_llm, bg="#202227", fg=TXT, bd=0,
                  font=FONT, padx=14, pady=4, activebackground="#2a2d33").pack(side="left")
        tk.Button(bar, text="测试连接", command=self._test_llm, bg="#202227", fg=TXT, bd=0,
                  font=FONT, padx=14, pady=4, activebackground="#2a2d33").pack(side="left", padx=(8, 0))
        self.llm_status_lbl = tk.Label(bar, text="", bg=PANEL, fg=DIM, font=FONT_S, anchor="w")
        self.llm_status_lbl.pack(side="left", padx=12)
        self._refresh_llm_status()

        # ---- 知识库 ----
        k = tk.Frame(box, bg=PANEL)
        k.pack(fill="both", expand=True)
        head = tk.Frame(k, bg=PANEL)
        head.pack(fill="x", padx=14, pady=(12, 4))
        tk.Label(head, text="知识库", bg=PANEL, fg="#c7d6ec", font=FONT_M).pack(side="left")
        self.kb_stat = tk.Label(head, text="", bg=PANEL, fg=DIM2, font=FONT_S)
        self.kb_stat.pack(side="left", padx=12)
        tk.Button(head, text="添加文档…", command=self._kb_add, bg="#202227", fg=TXT, bd=0,
                  font=FONT, padx=12, pady=3, activebackground="#2a2d33").pack(side="right")
        tk.Button(head, text="移除选中", command=self._kb_del, bg="#202227", fg=TXT, bd=0,
                  font=FONT, padx=12, pady=3, activebackground="#2a2d33").pack(side="right", padx=(0, 8))

        tk.Label(k, text="知识库只提供方法、定义与流程说明；回答里的数值一律取自本次运行结果。",
                 bg=PANEL, fg=DIM2, font=FONT_S, anchor="w").pack(fill="x", padx=14)

        self.kb_list = tk.Listbox(k, bg=PANEL2, fg=TXT, selectbackground="#1d3a5c",
                                  borderwidth=0, highlightthickness=0, font=FONT, activestyle="none")
        self.kb_list.pack(fill="both", expand=True, padx=14, pady=(6, 12))
        self._refresh_kb()

    # ---------- 设置动作 ----------
    def _collect_cfg(self) -> dict:
        return {
            "provider": self.cfg_provider.get(),
            "model": self.cfg_model.get().strip(),
            "base_url": self.cfg_base.get().strip(),
            "api_key": self.cfg_key.get().strip(),
        }

    def _save_llm(self) -> None:
        llm.save_config(self._collect_cfg())
        self._refresh_llm_status()
        self.llm_status_lbl.configure(text="已保存（llm.json，不入库）", fg=ACCENT)

    def _test_llm(self) -> None:
        cfg = self._collect_cfg()
        llm.save_config(cfg)
        self.llm_status_lbl.configure(text="测试中…", fg=DIM)

        def work():
            r = llm.test_connection(cfg)
            msg = ("连通：%s（%s）" % (r.get("model"), r.get("source"))) if r.get("ok") else ("失败：%s" % r.get("error"))
            self.q.put(("llm_test", (r.get("ok"), msg)))

        threading.Thread(target=work, daemon=True).start()

    def _refresh_llm_status(self) -> None:
        st = llm.status()
        color = ACCENT if st["available"] else AMBER
        self.llm_status_lbl.configure(
            text="当前：%s · %s%s" % (st["label"], st["model"], "" if st["available"] else "（不可用）"),
            fg=color)

    def _refresh_kb(self) -> None:
        docs = kbmod.list_docs()
        st = kbmod.stats()
        self.kb_stat.configure(text="%d 个文档 / %d 个片段" % (st["docs"], st["chunks"]))
        self.kb_list.delete(0, "end")
        self._kb_docs = docs
        for d in docs:
            self.kb_list.insert("end", "  %s   （%d 段）" % (d["title"], d["chunks"]))

    def _kb_add(self) -> None:
        paths = filedialog.askopenfilenames(
            title="选择要入库的文档",
            filetypes=[("文本文档", "*.txt *.md *.docx"), ("PDF（需 pypdf）", "*.pdf"), ("全部文件", "*.*")])
        if not paths:
            return
        ok, fail = [], []
        for path in paths:
            try:
                r = kbmod.add_document(path)
                ok.append("%s（%d 段）" % (r["title"], r["chunks"]))
            except Exception as exc:  # noqa: BLE001
                fail.append("%s：%s" % (Path(path).name, exc))
        self._refresh_kb()
        msg = "已入库：" + "、".join(ok) if ok else "没有文档入库"
        if fail:
            msg += "\n失败：" + "；".join(fail)
        messagebox.showinfo("知识库", msg)

    def _kb_del(self) -> None:
        sel = self.kb_list.curselection()
        if not sel:
            return
        doc = self._kb_docs[sel[0]]
        if messagebox.askyesno("知识库", "移除《%s》？" % doc["title"]):
            kbmod.delete_doc(doc["id"])
            self._refresh_kb()

    # ---------- 数据 ----------
    def _load_cases(self) -> None:
        self.cases = sorted(p.name for p in CASES.iterdir() if p.is_dir()) if CASES.is_dir() else []
        self.case_list.delete(0, "end")
        for c in self.cases:
            self.case_list.insert("end", "  " + c)
        if self.cases:
            self.case_list.selection_set(0)
            self.selected = self.cases[0]
        e, l = engine_info(), llm_status()
        self.engine_lbl.configure(
            text="OpenDSS %s\n本地模型 %s\nv%s" % (
                e.get("version") or "不可用",
                "已就绪" if l["available"] else "未找到",
                __version__))

    def _on_case(self, _evt=None) -> None:
        sel = self.case_list.curselection()
        if sel:
            self.selected = self.cases[sel[0]]
            if hasattr(self, "case_var"):
                self.case_var.set(self.selected)

    # ---------- 组合框选项 ----------
    def _model_choices(self) -> list[str]:
        return ["本地 Qwen2.5-3B", "在线接口（OpenAI 兼容）"]

    def _model_choice_label(self) -> str:
        return "本地 Qwen2.5-3B" if llm.load_config().get("provider") == "local" else "在线接口（OpenAI 兼容）"

    def _apply_model_choice(self) -> None:
        cfg = llm.load_config()
        cfg["provider"] = "local" if self.model_var.get().startswith("本地") else "openai"
        llm.save_config(cfg)

    def _kb_choices(self) -> list[str]:
        out = ["全部文档", "关闭知识库"]
        for d in kbmod.list_docs():
            out.append("仅：" + d["title"])
        return out

    def _kb_choice_label(self) -> str:
        return "全部文档" if kbmod.stats()["docs"] else "关闭知识库"

    def _kb_filter(self) -> tuple[bool, list[int] | None]:
        choice = self.kb_var.get() if hasattr(self, "kb_var") else "全部文档"
        if choice.startswith("关闭"):
            return False, None
        if choice.startswith("仅："):
            title = choice[2:]
            ids = [d["id"] for d in kbmod.list_docs() if d["title"] == title]
            return True, ids or None
        return True, None

    def _start(self) -> None:
        if hasattr(self, "case_var"):
            self.selected = self.case_var.get()
        if hasattr(self, "model_var"):
            self._apply_model_choice()
        self._run()

    def _new(self) -> None:
        self.result = None
        self.show_home()

    # ---------- 运行 ----------
    def _run(self) -> None:
        if not self.selected or self.selected not in self.cases:
            messagebox.showinfo("提示", "请选择一个算例")
            return
        name = self.selected
        self.show_home_loading(name)

        def work():
            try:
                out = RUNS / (name + "_latest")
                res = analyze(CASES / name, out)
                self.q.put(("result", (out, res)))
            except Exception as exc:  # noqa: BLE001
                self.q.put(("error", "%s: %s" % (type(exc).__name__, exc)))

        threading.Thread(target=work, daemon=True).start()

    def show_home_loading(self, name: str) -> None:
        self._clear()
        box = tk.Frame(self.view, bg=BG)
        box.place(relx=0.5, rely=0.42, anchor="center")
        brand_icon(box, 64, BG).pack()
        tk.Label(box, text="正在分析 %s …" % name, bg=BG, fg=TXT, font=FONT_L).pack(pady=(18, 6))
        tk.Label(box, text="故障隔离 → 联络候选 → OpenDSS 三相潮流 → 门禁判定",
                 bg=BG, fg=DIM2, font=FONT_S).pack()

    def _drain(self) -> None:
        try:
            while True:
                kind, payload = self.q.get_nowait()
                if kind == "result":
                    self.run_dir, self.result = payload
                    self.show_results()
                elif kind == "error":
                    messagebox.showerror("分析失败", str(payload))
                    self.show_home()
                elif kind == "answer":
                    self.answer.configure(text=str(payload))
                elif kind == "answer_err":
                    self.answer.configure(text=str(payload))
                elif kind == "llm_test":
                    ok, msg = payload
                    self.llm_status_lbl.configure(text=msg, fg=ACCENT if ok else RED)
        except queue.Empty:
            pass
        self.after(120, self._drain)

    def _on_cand(self, _evt=None) -> None:
        sel = self.tree.selection()
        if not sel or not self.result:
            return
        for c in self.result["candidates"]:
            if c["id"] == sel[0]:
                self._show_detail(c)
                break

    def _show_detail(self, c: dict) -> None:
        parts: list[tuple[str, str]] = [
            ("%s · 联络 %s\n" % (c["id"], c["tie_id"]), "head"),
            ("恢复 %.0f kW，其中重要负荷 %.0f kW；动作 %d 次\n\n"
             % (c["restored_load_kw"], c["restored_essential_kw"], c["op_count"]), "dim"),
        ]
        for g in c["gates"]:
            parts.append(("%s %s  " % (g["gate"], g["name"]), "head"))
            parts.append(("[%s]\n" % g["verdict"], g["verdict"]))
            for rs in g.get("reasons", []):
                parts.append(("  · " + rs["detail"] + "\n", "dim"))
        if c.get("sim", {}).get("bus_voltage_pu"):
            vs = "，".join("%s %.3f" % (b, v["min_pu"]) for b, v in c["sim"]["bus_voltage_pu"].items())
            parts.append(("\n母线电压(pu)：" + vs + "\n", "dim"))
        self.detail.configure(state="normal")
        self.detail.delete("1.0", "end")
        for text, tag in parts:
            self.detail.insert("end", text, tag)
        self.detail.configure(state="disabled")

    def _ask(self) -> None:
        if not self.result:
            return
        q = self.entry.get().strip() or "哪个候选最优，为什么？"
        self.answer.configure(text="思考中…")

        def work():
            try:
                use_kb, doc_ids = self._kb_filter()
                r = qa_answer(q, self.result, use_kb=use_kb, kb_filter=doc_ids)
                tag = {"local": "本地模型", "openai": "在线模型",
                       "local-fallback": "本地模型（在线接口失败已降级）",
                       "rule": "规则模板"}.get(r.get("source"), r.get("source") or "未知")
                text = r["answer"] + "\n\n[来源：%s" % tag
                if r.get("model"):
                    text += " · %s" % r["model"]
                text += "]"
                if r.get("kb_refs"):
                    text += "\n[知识库：%s]" % "；".join(
                        "%s 第%d段" % (x["title"], x["seq"]) for x in r["kb_refs"][:3])
                self.q.put(("answer", text))
            except Exception as exc:  # noqa: BLE001
                self.q.put(("answer_err", "提问失败：%s" % exc))

        threading.Thread(target=work, daemon=True).start()

    def _open_run(self) -> None:
        import os
        path = self.run_dir or RUNS
        try:
            os.startfile(str(path))  # noqa: S606
        except Exception:
            pass


def _concl_text(c: str) -> str:
    return {"has_reviewable": "存在可复核方案", "conditional_only": "仅条件候选",
            "all_rejected": "全部否决", "no_candidate": "无候选", "blocked": "隔离未成立"}.get(c, c)


def _concl_color(c: str) -> str:
    return {"has_reviewable": ACCENT, "conditional_only": AMBER,
            "all_rejected": RED, "no_candidate": DIM, "blocked": RED}.get(c, TXT)


def main() -> int:
    App().mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
