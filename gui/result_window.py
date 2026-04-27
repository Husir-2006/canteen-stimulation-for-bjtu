from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

import pandas as pd

from analysis_module import AnalysisModule


class ResultWindow(tk.Toplevel):
    """Compatibility viewer for callers that still open a standalone result window."""

    def __init__(
        self,
        parent,
        df: pd.DataFrame,
        config: dict,
        canteen_records: dict[str, pd.DataFrame] | None = None,
        meta: dict | None = None,
    ):
        super().__init__(parent)
        self.title("仿真结果")
        self.geometry("1040x720")
        self.configure(bg="#EDF3FB")

        self.analysis = AnalysisModule()
        self.analysis_result = self.analysis.analyze(df, config, canteen_records or {}, meta or {})

        card = tk.Frame(self, bg="#FFFFFF", highlightbackground="#D8E2F1", highlightthickness=1)
        card.pack(fill="both", expand=True, padx=18, pady=18)

        header = tk.Frame(card, bg="#FFFFFF")
        header.pack(fill="x", padx=20, pady=(18, 10))
        tk.Label(header, text="仿真结果概览", bg="#FFFFFF", fg="#162033", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        tk.Label(
            header,
            text="这是兼容旧接口的简版结果窗口。完整结果建议直接在新版主界面查看。",
            bg="#FFFFFF",
            fg="#6E7C93",
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(6, 0))

        body = tk.Frame(card, bg="#FFFFFF")
        body.pack(fill="both", expand=True, padx=20, pady=(0, 18))

        self._build_report_table(body)
        self._build_summary_text(body)

        ttk.Button(body, text="导出报告", command=self.export_report).pack(anchor="e", pady=(12, 0))

    def _build_report_table(self, parent):
        wrapper = tk.Frame(parent, bg="#FFFFFF")
        wrapper.pack(fill="x")

        tree = ttk.Treeview(wrapper, columns=("metric", "value"), show="headings", height=10)
        tree.heading("metric", text="指标")
        tree.heading("value", text="结果")
        tree.column("metric", width=260, anchor="w")
        tree.column("value", width=220, anchor="center")
        tree.pack(side="left", fill="x", expand=True)

        scrollbar = ttk.Scrollbar(wrapper, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        for key, value in self.analysis_result.get("report", {}).items():
            tree.insert("", "end", values=(key, value))

    def _build_summary_text(self, parent):
        wrapper = tk.Frame(parent, bg="#F5F9FF")
        wrapper.pack(fill="both", expand=True, pady=(16, 0))

        text = tk.Text(
            wrapper,
            height=10,
            wrap="word",
            bg="#F5F9FF",
            fg="#162033",
            relief="flat",
            borderwidth=0,
            font=("Segoe UI", 10),
            padx=12,
            pady=12,
        )
        text.insert("1.0", self.analysis_result.get("summary", "暂无建议"))
        text.configure(state="disabled")
        text.pack(fill="both", expand=True)

    def export_report(self):
        filename = self.analysis.save_report(self.analysis_result)
        messagebox.showinfo("导出成功", f"报告已生成：\n{filename}")
