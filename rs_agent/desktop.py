# -*- coding: utf-8 -*-
"""原生桌面客户端（Tk）：对齐「配电网供电可靠性智能体」的界面形态。

    python -m rs_agent.desktop

布局：左侧品牌与导航（新会话 / 算例 / 校核明细 / 证据问答），右侧欢迎页与结果页。
不依赖浏览器引擎，双击即用。
"""
from __future__ import annotations

import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from . import __version__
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

    def _build_sidebar(self) -> None:
        side = tk.Frame(self, bg=SIDE, width=268)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        head = tk.Frame(side, bg=SIDE)
        head.pack(fill="x", padx=14, pady=(16, 10))
        brand_icon(head, 26, SIDE).pack(side="left")
        tk.Label(head, text="新型配电系统恢复智能体", bg=SIDE, fg=TXT,
                 font=("Microsoft YaHei UI", 10, "bold"), anchor="w").pack(side="left", padx=(8, 0))

        # 新建分析（圆角主按钮）
        btn_cv = tk.Canvas(side, height=38, bg=SIDE, highlightthickness=0, bd=0)
        btn_cv.pack(fill="x", padx=14, pady=(4, 14))
        self._primary_btn(btn_cv, "＋   新建分析", self._new)

        for key, icon, label in [("cases", "▤", "算例"), ("detail", "◈", "校核明细"),
                                 ("qa", "◇", "证据问答"), ("settings", "⚙", "设置")]:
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

        icon = brand_icon(box, 64, BG)
        icon.pack()

        row = tk.Frame(box, bg=BG)
        row.pack(pady=(18, 0))
        tk.Label(row, text="开始一次配电系统恢复分析", bg=BG, fg=TXT, font=FONT_L).pack(side="left")
        badge = tk.Label(row, text="预览版", bg="#23262c", fg=DIM, font=FONT_S, padx=8, pady=2)
        badge.pack(side="left", padx=(10, 0))

        # 组合框（圆角）
        comp = tk.Canvas(box, width=620, height=104, bg=BG, highlightthickness=0, bd=0)
        comp.pack(pady=(26, 0))
        round_rect(comp, 1, 1, 619, 103, 16, fill=PANEL, outline=LINE)
        comp.create_text(22, 26, text="选择算例后开始：断面 → 隔离 → 候选 → 三相校核 → 证据",
                         fill=DIM2, anchor="w", font=FONT)

        self.case_var = tk.StringVar(value=(self.selected or (self.cases[0] if self.cases else "（无算例）")))
        menu = tk.OptionMenu(comp, self.case_var, *(self.cases or ["（无算例）"]))
        menu.configure(bg=PANEL2, fg=TXT, activebackground="#2a2d33", activeforeground=TXT,
                       highlightthickness=0, bd=0, font=FONT, anchor="w", width=18)
        menu["menu"].configure(bg=PANEL2, fg=TXT, activebackground="#2a2d33",
                               activeforeground=TXT, font=FONT)
        comp.create_window(20, 66, window=menu, anchor="w", width=210, height=30)

        go = tk.Canvas(comp, width=120, height=34, bg=PANEL, highlightthickness=0, bd=0)
        round_rect(go, 1, 1, 119, 33, 9, fill=ACCENT, outline="")
        go.create_text(60, 17, text="开始分析", fill="#04140a", font=("Microsoft YaHei UI", 9, "bold"))
        go.bind("<Button-1>", lambda e: self._start())
        comp.create_window(590, 66, window=go, anchor="e", width=120, height=34)

        tip = ("失电母线将根据故障断面自动识别；候选排序按重要负荷优先，"
               "保护定值缺失时结论为条件候选。")
        tk.Label(box, text=tip, bg=BG, fg=DIM2, font=FONT_S).pack(pady=(16, 0))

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
        if key == "cases":
            self.show_home()
        elif key == "detail":
            if self.result:
                self.show_results()
            else:
                self.show_home()
        elif key == "qa":
            if self.result:
                self.show_results()
                self.entry.focus_set()
            else:
                self.show_home()
        elif key == "settings":
            self._show_settings()

    def _show_settings(self) -> None:
        self._clear()
        box = tk.Frame(self.view, bg=BG)
        box.pack(fill="both", expand=True, padx=22, pady=18)
        tk.Label(box, text="设置", bg=BG, fg=TXT, font=("Microsoft YaHei UI", 12, "bold")).pack(anchor="w")
        e, l = engine_info(), llm_status()
        info = [
            ("计算引擎", "OpenDSS %s（%s）" % (e.get("version") or "?", "可用" if e.get("ok") else "不可用")),
            ("本地模型", l["model"] if l["available"] else "未找到"),
            ("模型后端", "llama.cpp llama-server，端口 8391 起"),
            ("智能体版本", __version__),
            ("工程目录", str(ROOT)),
        ]
        for k, v in info:
            row = tk.Frame(box, bg=PANEL)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=k, bg=PANEL, fg=DIM, font=FONT_S, width=12, anchor="w").pack(side="left", padx=12, pady=9)
            tk.Label(row, text=v, bg=PANEL, fg=TXT, font=FONT, anchor="w").pack(side="left")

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

    def _start(self) -> None:
        if hasattr(self, "case_var"):
            self.selected = self.case_var.get()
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
                r = qa_answer(q, self.result)
                tag = "本地模型" if r["source"] == "local-llm" else "规则模板"
                self.q.put(("answer", r["answer"] + "\n\n[来源：%s]" % tag))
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
