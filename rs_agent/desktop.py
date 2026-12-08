# -*- coding: utf-8 -*-
"""原生桌面客户端（Tk）：不依赖浏览器引擎，双击即用。

    python -m rs_agent.desktop

布局：左侧算例与运行按钮，右侧 KPI / 候选表 / 门禁明细 / 证据问答。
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

BG = "#0b1220"
PANEL = "#131c2e"
LINE = "#25314a"
TXT = "#e6edf7"
DIM = "#8fa3bf"
ACCENT = "#22c55e"
AMBER = "#f59e0b"
RED = "#ef4444"
FONT = ("Microsoft YaHei UI", 9)


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("新型配电系统恢复智能体 · 故障转供")
        self.geometry("1180x720")
        self.minsize(980, 620)
        self.configure(bg=BG)

        self.cases: list[str] = []
        self.selected: str | None = None
        self.run_dir: Path | None = None
        self.result: dict | None = None
        self.q: "queue.Queue[tuple[str, object]]" = queue.Queue()

        self._style()
        self._layout()
        self._load_cases()
        self.after(120, self._drain)

    # ---------- 样式 ----------
    def _style(self) -> None:
        st = ttk.Style(self)
        try:
            st.theme_use("clam")
        except tk.TclError:
            pass
        st.configure(".", background=BG, foreground=TXT, font=FONT)
        st.configure("TFrame", background=BG)
        st.configure("Card.TFrame", background=PANEL, relief="flat")
        st.configure("TLabel", background=BG, foreground=TXT, font=FONT)
        st.configure("Dim.TLabel", background=PANEL, foreground=DIM, font=("Microsoft YaHei UI", 8))
        st.configure("H1.TLabel", background=BG, foreground=TXT, font=("Microsoft YaHei UI", 13, "bold"))
        st.configure("K.TLabel", background=PANEL, foreground=DIM, font=("Microsoft YaHei UI", 8))
        st.configure("V.TLabel", background=PANEL, foreground=TXT, font=("Microsoft YaHei UI", 18, "bold"))
        st.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=TXT,
                     rowheight=26, borderwidth=0, font=FONT)
        st.configure("Treeview.Heading", background="#18233a", foreground=DIM, borderwidth=0,
                     font=("Microsoft YaHei UI", 8))
        st.map("Treeview", background=[("selected", "#1d3a5c")])
        st.configure("TButton", background="#1f2b44", foreground=TXT, borderwidth=0, font=FONT)
        st.map("TButton", background=[("active", "#2a3a5c")])

    # ---------- 布局 ----------
    def _layout(self) -> None:
        outer = ttk.Frame(self, padding=12)
        outer.pack(fill="both", expand=True)

        left = tk.Frame(outer, bg=PANEL, width=250)
        left.pack(side="left", fill="y", padx=(0, 12))
        left.pack_propagate(False)

        tk.Label(left, text="⚡ 恢复智能体", bg=PANEL, fg=TXT,
                 font=("Microsoft YaHei UI", 12, "bold"), anchor="w").pack(fill="x", padx=12, pady=(14, 2))
        tk.Label(left, text="故障隔离 · 联络转供 · 三相校核", bg=PANEL, fg=DIM,
                 font=("Microsoft YaHei UI", 8), anchor="w").pack(fill="x", padx=12, pady=(0, 12))

        tk.Label(left, text="算例", bg=PANEL, fg=DIM, font=("Microsoft YaHei UI", 8),
                 anchor="w").pack(fill="x", padx=12)
        self.case_list = tk.Listbox(left, bg="#18233a", fg=TXT, selectbackground="#1d3a5c",
                                    selectforeground=TXT, borderwidth=0, highlightthickness=0,
                                    font=FONT, activestyle="none")
        self.case_list.pack(fill="both", expand=True, padx=10, pady=(4, 8))
        self.case_list.bind("<<ListboxSelect>>", self._on_case)

        self.btn_run = ttk.Button(left, text="开始分析", command=self._run)
        self.btn_run.pack(fill="x", padx=10, pady=4)
        ttk.Button(left, text="打开结果目录", command=self._open_run).pack(fill="x", padx=10, pady=4)

        self.engine_lbl = tk.Label(left, text="", bg=PANEL, fg=DIM, justify="left",
                                   anchor="w", font=("Microsoft YaHei UI", 8), wraplength=220)
        self.engine_lbl.pack(fill="x", padx=12, pady=12)

        right = ttk.Frame(outer)
        right.pack(side="left", fill="both", expand=True)

        self.status = ttk.Label(right, text="就绪", style="H1.TLabel")
        self.status.pack(fill="x", pady=(0, 8))

        kpi = ttk.Frame(right, style="Card.TFrame")
        kpi.pack(fill="x", pady=(0, 10))
        self.kpi_vals = {}
        for i, (key, label) in enumerate([("dead", "失电母线"), ("cand", "候选方案"),
                                          ("load", "可恢复负荷 kW"), ("concl", "结论")]):
            cell = tk.Frame(kpi, bg=PANEL)
            cell.grid(row=0, column=i, sticky="nsew", padx=14, pady=10)
            kpi.columnconfigure(i, weight=1)
            tk.Label(cell, text=label, bg=PANEL, fg=DIM, font=("Microsoft YaHei UI", 8),
                     anchor="w").pack(fill="x")
            v = tk.Label(cell, text="–", bg=PANEL, fg=TXT,
                         font=("Microsoft YaHei UI", 17, "bold"), anchor="w")
            v.pack(fill="x")
            self.kpi_vals[key] = v

        mid = ttk.Frame(right)
        mid.pack(fill="both", expand=True)

        table_card = tk.Frame(mid, bg=PANEL)
        table_card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(table_card, text="转供候选", bg=PANEL, fg="#c7d6ec",
                 font=("Microsoft YaHei UI", 10), anchor="w").pack(fill="x", padx=12, pady=(10, 4))
        cols = ("id", "tie", "load", "ess", "concl")
        self.tree = ttk.Treeview(table_card, columns=cols, show="headings", height=10)
        heads = {"id": ("候选", 70), "tie": ("联络", 80), "load": ("恢复kW", 95),
                 "ess": ("重要kW", 95), "concl": ("结论", 110)}
        for c in cols:
            self.tree.heading(c, text=heads[c][0], anchor="w")
            self.tree.column(c, width=heads[c][1], anchor="w", stretch=True)
        self.tree.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.tree.bind("<<TreeviewSelect>>", self._on_cand)

        detail_card = tk.Frame(mid, bg=PANEL, width=390)
        detail_card.pack(side="left", fill="both", padx=(0, 0))
        detail_card.pack_propagate(False)
        tk.Label(detail_card, text="校核明细", bg=PANEL, fg="#c7d6ec",
                 font=("Microsoft YaHei UI", 10), anchor="w").pack(fill="x", padx=12, pady=(10, 4))
        self.detail = tk.Text(detail_card, bg=PANEL, fg=TXT, borderwidth=0, highlightthickness=0,
                              font=("Microsoft YaHei UI", 9), wrap="word", padx=10, pady=6,
                              insertbackground=TXT)
        self.detail.pack(fill="both", expand=True, padx=6, pady=(0, 10))
        self.detail.tag_configure("pass", foreground="#86efac")
        self.detail.tag_configure("violation", foreground="#fca5a5")
        self.detail.tag_configure("not_evaluated", foreground="#fcd34d")
        self.detail.tag_configure("dim", foreground=DIM)
        self.detail.tag_configure("head", foreground="#c7d6ec", font=("Microsoft YaHei UI", 10, "bold"))
        self.detail.configure(state="disabled")

        ask = tk.Frame(right, bg=PANEL)
        ask.pack(fill="x", pady=(10, 0))
        tk.Label(ask, text="证据问答（本地模型）", bg=PANEL, fg="#c7d6ec",
                 font=("Microsoft YaHei UI", 9), anchor="w").pack(fill="x", padx=12, pady=(8, 2))
        row = tk.Frame(ask, bg=PANEL)
        row.pack(fill="x", padx=12, pady=(0, 8))
        self.entry = tk.Entry(row, bg="#18233a", fg=TXT, insertbackground=TXT, borderwidth=0,
                              font=FONT)
        self.entry.pack(side="left", fill="x", expand=True, ipady=6)
        self.entry.bind("<Return>", lambda e: self._ask())
        ttk.Button(row, text="提问", command=self._ask).pack(side="left", padx=(8, 0))
        self.answer = tk.Label(ask, text="尚未提问。", bg=PANEL, fg=DIM, justify="left",
                               anchor="w", wraplength=900, font=("Microsoft YaHei UI", 9))
        self.answer.pack(fill="x", padx=12, pady=(0, 10))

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
        text = "OpenDSS %s\n" % (e.get("version") or "不可用")
        text += "本地模型：%s\n" % (("已就绪 · " + l["model"]) if l["available"] else "未找到")
        text += "版本 %s" % __version__
        self.engine_lbl.configure(text=text)

    def _on_case(self, _evt=None) -> None:
        sel = self.case_list.curselection()
        if sel:
            self.selected = self.cases[sel[0]]

    # ---------- 运行 ----------
    def _run(self) -> None:
        if not self.selected:
            return
        self.btn_run.configure(state="disabled", text="分析中…")
        self.status.configure(text="正在分析：%s" % self.selected)

        def work():
            try:
                out = RUNS / (self.selected + "_latest")
                res = analyze(CASES / self.selected, out)
                self.q.put(("result", (out, res)))
            except Exception as exc:  # noqa: BLE001
                self.q.put(("error", "%s: %s" % (type(exc).__name__, exc)))

        threading.Thread(target=work, daemon=True).start()

    def _drain(self) -> None:
        try:
            while True:
                kind, payload = self.q.get_nowait()
                if kind == "result":
                    self.run_dir, self.result = payload
                    self._render()
                elif kind == "error":
                    self.status.configure(text="分析失败")
                    messagebox.showerror("分析失败", str(payload))
                elif kind == "answer":
                    self.answer.configure(text=str(payload))
                elif kind == "answer_err":
                    self.answer.configure(text=str(payload))
        except queue.Empty:
            pass
        self.after(120, self._drain)

    def _render(self) -> None:
        r = self.result
        s = r["summary"]
        snap = r["snapshot"]
        self.status.configure(text="结论：%s" % _concl_text(s["conclusion"]))
        self.kpi_vals["dead"].configure(text=str(len(snap["dead_buses"])))
        self.kpi_vals["cand"].configure(text=str(s["candidate_count"]))
        self.kpi_vals["load"].configure(text="%d" % round(s["restored_load_kw"]))
        self.kpi_vals["concl"].configure(text=_concl_text(s["conclusion"]),
                                         fg=_concl_color(s["conclusion"]))
        self.tree.delete(*self.tree.get_children())
        for c in r["candidates"]:
            self.tree.insert("", "end", iid=c["id"], values=(
                c["id"], c["tie_id"], "%.0f" % c["restored_load_kw"],
                "%.0f" % c["restored_essential_kw"], c["conclusion"]))
        if r["candidates"]:
            self.tree.selection_set(r["candidates"][0]["id"])
            self._show_detail(r["candidates"][0])
        else:
            self._set_detail([("没有找到可行候选\n", "dim")])
        self.btn_run.configure(state="normal", text="开始分析")
        self.answer.configure(text="结果已更新，可提问。")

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
        self._set_detail(parts)

    def _set_detail(self, parts: list[tuple[str, str]]) -> None:
        self.detail.configure(state="normal")
        self.detail.delete("1.0", "end")
        for text, tag in parts:
            self.detail.insert("end", text, tag)
        self.detail.configure(state="disabled")

    # ---------- 问答 ----------
    def _ask(self) -> None:
        if not self.result:
            self.answer.configure(text="请先运行一次分析。")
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
        import subprocess

        path = self.run_dir or RUNS
        try:
            os.startfile(str(path))  # noqa: S606
        except Exception:
            subprocess.Popen(["explorer", str(path)])


def _concl_text(c: str) -> str:
    return {"has_reviewable": "存在可复核方案", "conditional_only": "仅条件候选",
            "all_rejected": "全部否决", "no_candidate": "无候选", "blocked": "隔离未成立"}.get(c, c)


def _concl_color(c: str) -> str:
    return {"has_reviewable": ACCENT, "conditional_only": AMBER,
            "all_rejected": RED, "no_candidate": DIM, "blocked": RED}.get(c, TXT)


def main() -> int:
    app = App()
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
