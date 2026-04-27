from __future__ import annotations

import threading
import tkinter as tk
from tkinter import ttk

from analysis_module import AnalysisModule
from gui.result_window import ResultWindow
from simulation_engine import SimulationEngine


class SimulationWindow(tk.Toplevel):
    """Lightweight compatibility runner for older standalone simulation flows."""

    def __init__(self, parent, config: dict):
        super().__init__(parent)
        self.title("仿真运行")
        self.geometry("860x560")
        self.configure(bg="#EDF3FB")

        self.config_data = config
        self.engine = SimulationEngine()
        self.analyzer = AnalysisModule()

        card = tk.Frame(self, bg="#FFFFFF", highlightbackground="#D8E2F1", highlightthickness=1)
        card.pack(fill="both", expand=True, padx=18, pady=18)

        tk.Label(card, text="兼容运行窗口", bg="#FFFFFF", fg="#162033", font=("Segoe UI", 16, "bold")).pack(
            anchor="w",
            padx=20,
            pady=(18, 6),
        )
        tk.Label(
            card,
            text="这是给旧入口保留的简版运行窗口。推荐直接使用新版主界面获得更完整的动画和结果页。",
            bg="#FFFFFF",
            fg="#6E7C93",
            font=("Segoe UI", 10),
        ).pack(anchor="w", padx=20)

        self.status_var = tk.StringVar(value="准备开始")
        self.progress = ttk.Progressbar(card, maximum=100)
        self.progress.pack(fill="x", padx=20, pady=(18, 12))
        tk.Label(card, textvariable=self.status_var, bg="#FFFFFF", fg="#162033", font=("Segoe UI", 10)).pack(
            anchor="w",
            padx=20,
        )

        self.log_text = tk.Text(
            card,
            height=16,
            wrap="word",
            bg="#F5F9FF",
            fg="#162033",
            relief="flat",
            borderwidth=0,
            font=("Segoe UI", 10),
            padx=12,
            pady=12,
        )
        self.log_text.pack(fill="both", expand=True, padx=20, pady=(12, 20))

        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        def progress_callback(payload: dict):
            self.after(0, lambda: self._update_progress(payload))

        df, canteens, meta = self.engine.simulate(self.config_data, progress_callback=progress_callback)
        self.after(0, lambda: self._finish(df, canteens, meta))

    def _update_progress(self, payload: dict):
        self.progress["value"] = payload.get("progress", 0.0)
        minute = int(payload.get("minute", 0)) + 1
        duration = int(payload.get("duration", 0))
        self.status_var.set(f"第 {minute} / {duration} 分钟")
        if minute == 1 or minute % 10 == 0 or minute == duration:
            self.log_text.insert(
                tk.END,
                f"第 {minute} 分钟：队列 {payload.get('queue_length', 0)} 人，"
                f"平均等待 {payload.get('avg_waiting_time', 0.0):.2f} 分钟。\n",
            )
            self.log_text.see(tk.END)

    def _finish(self, df, canteens, meta):
        self.status_var.set("仿真完成")
        self.progress["value"] = 100
        self.log_text.insert(tk.END, "仿真完成，结果窗口即将打开。\n")
        self.log_text.see(tk.END)
        ResultWindow(self, df, self.config_data, canteens, meta)
