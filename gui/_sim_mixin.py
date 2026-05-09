from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, ttk

import pandas as pd


class SimMixin:
    """Simulation page UI and all simulation lifecycle methods."""

    def _build_sim_page(self):
        container = tk.Frame(self.sim_page, bg=self.colors["bg"])
        container.pack(fill="both", expand=True)

        top_row = tk.Frame(container, bg=self.colors["bg"])
        top_row.pack(fill="x")

        status_card, status_body = self._make_card(
            top_row, "运行状态", "脉冲状态点、平滑进度条和实时关键指标会在这里更新。"
        )
        status_card.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=(0, 12))
        self._build_status_card(status_body)

        metric_card, metric_body = self._make_card(
            top_row, "实时指标", "运行中会持续刷新最重要的 6 个数据点。"
        )
        metric_card.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=(0, 12))
        self._build_live_metrics(metric_body)

        log_row = tk.Frame(container, bg=self.colors["bg"])
        log_row.pack(fill="both", expand=True)

        log_card, log_body = self._make_card(
            log_row, "实时日志", "关键进度会自动记录，便于观察仿真过程。"
        )
        log_card.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=(0, 12))
        self._build_log_area(log_body)

        summary_card, summary_body = self._make_card(
            log_row, "运行摘要", "完成后会自动跳转到结果页，也可以手动返回配置继续调整。"
        )
        summary_card.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=(0, 12))
        self._build_summary_panel(summary_body)

    def _build_status_card(self, parent):
        row = tk.Frame(parent, bg=self.colors["surface"])
        row.pack(fill="x")

        self.status_canvas = tk.Canvas(
            row, width=30, height=30, bg=self.colors["surface"], highlightthickness=0, bd=0
        )
        self.status_canvas.pack(side="left", padx=(0, 10))
        self.status_dot = self.status_canvas.create_oval(8, 8, 22, 22, fill="#A3AEBF", outline="")

        text_block = tk.Frame(row, bg=self.colors["surface"])
        text_block.pack(side="left", fill="x", expand=True)
        tk.Label(text_block, textvariable=self.status_var,
                 bg=self.colors["surface"], fg=self.colors["text"],
                 font=self.font_section, anchor="w").pack(fill="x")
        tk.Label(text_block, textvariable=self.phase_var,
                 bg=self.colors["surface"], fg=self.colors["muted"],
                 font=self.font_body, anchor="w", justify="left").pack(fill="x", pady=(6, 0))

        progress_row = tk.Frame(parent, bg=self.colors["surface"])
        progress_row.pack(fill="x", pady=(20, 10))
        self.progress = ttk.Progressbar(progress_row, style="Thin.Horizontal.TProgressbar", maximum=100)
        self.progress.pack(side="left", fill="x", expand=True, padx=(0, 12))
        tk.Label(progress_row, textvariable=self.progress_text_var,
                 bg=self.colors["surface"], fg=self.colors["accent"],
                 font=self.font_metric).pack(side="right")

        control_row = tk.Frame(parent, bg=self.colors["surface"])
        control_row.pack(fill="x", pady=(10, 0))
        self.start_btn = ttk.Button(control_row, text="开始运行", style="Accent.TButton",
                                    command=self.start_simulation)
        self.start_btn.pack(side="left", padx=(0, 10))
        self.pause_btn = ttk.Button(control_row, text="暂停", style="Soft.TButton",
                                    command=self.toggle_pause)
        self.pause_btn.pack(side="left", padx=(0, 10))
        self.resume_btn = ttk.Button(control_row, text="继续", style="Soft.TButton",
                                     command=self.resume_simulation)
        self.resume_btn.pack(side="left", padx=(0, 10))
        self.stop_btn = ttk.Button(control_row, text="停止", style="Danger.TButton",
                                   command=self.stop_simulation)
        self.stop_btn.pack(side="left")

    def _build_live_metrics(self, parent):
        labels = [
            ("仿真进度", "minute", "已模拟分钟 / 总分钟"),
            ("当前总队列", "queue", "全食堂排队人数之和（瞬时）"),
            ("平均等待", "wait", "已完成学生从入队到开始服务的平均时长"),
            ("已完成就餐", "served", "累计被服务完毕的学生数"),
            ("平均利用率", "util", "正在服务的窗口占总窗口比例"),
            ("最拥挤食堂", "busiest", "当前队列最长的食堂名"),
        ]
        for index, (title, key, hint) in enumerate(labels):
            outer = tk.Frame(parent, bg=self.colors["bg"])
            r, c = index // 2, index % 2
            outer.grid(row=r, column=c, sticky="nsew", padx=6, pady=6)
            parent.grid_columnconfigure(c, weight=1)
            parent.grid_rowconfigure(r, weight=1)

            shadow_br = tk.Frame(outer, bg=self.colors["shadow"])
            shadow_br.pack(fill="both", expand=True, padx=(0, 3), pady=(0, 3))
            highlight_tl = tk.Frame(shadow_br, bg=self.colors["surface_soft"])
            highlight_tl.pack(fill="both", expand=True, padx=(0, 1), pady=(0, 1))
            card = tk.Frame(highlight_tl, bg=self.colors["surface_soft"])
            card.pack(fill="both", expand=True, padx=(1, 0), pady=(1, 0))

            tk.Label(card, text=title, bg=self.colors["surface_soft"], fg=self.colors["muted"],
                     font=self.font_small).pack(anchor="w", padx=16, pady=(14, 2))
            tk.Label(card, textvariable=self.live_vars[key],
                     bg=self.colors["surface_soft"], fg=self.colors["text"],
                     font=self.font_stat).pack(anchor="w", padx=16, pady=(0, 4))
            tk.Label(card, text=hint, bg=self.colors["surface_soft"], fg=self.colors["muted"],
                     font=self.font_small, wraplength=240, justify="left", anchor="w").pack(
                anchor="w", padx=16, pady=(0, 14), fill="x")

    def _build_log_area(self, parent):
        wrapper = tk.Frame(parent, bg=self.colors["surface_soft"])
        wrapper.pack(fill="both", expand=True)
        scrollbar = ttk.Scrollbar(wrapper, orient="vertical")
        self.log_text = tk.Text(
            wrapper, height=18, wrap="word",
            bg=self.colors["surface_soft"], fg=self.colors["text"],
            insertbackground=self.colors["text"], relief="flat", borderwidth=0,
            font=self.font_body, padx=12, pady=12, yscrollcommand=scrollbar.set,
        )
        scrollbar.configure(command=self.log_text.yview)
        self.log_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _build_summary_panel(self, parent):
        lines = [
            "新增结果长页面：所有指标、图表、建议和分钟级明细都可以滚动查看。",
            "新增右侧滚动条：结果页内容再长也不会被截断。",
            "新增导出能力：一键导出文本报告和 CSV 明细。",
            "新增场景预设：均衡、高峰压力、快速演示三种模式。",
        ]
        for line in lines:
            item = tk.Frame(parent, bg=self.colors["surface"])
            item.pack(fill="x", pady=(0, 10))
            tk.Label(item, text="•", bg=self.colors["surface"], fg=self.colors["accent"],
                     font=self.font_section).pack(side="left", padx=(0, 8))
            tk.Label(item, text=line, bg=self.colors["surface"], fg=self.colors["text"],
                     font=self.font_body, justify="left", anchor="w",
                     wraplength=420).pack(side="left", fill="x", expand=True)

    # ── Simulation lifecycle ──────────────────────────────────────────────────

    def start_simulation(self):
        config = self._collect_config_from_ui(save_to_disk=True)
        if config is None:
            return
        if self.is_simulating:
            messagebox.showinfo("仿真进行中", "当前已有仿真正在运行，请先暂停或停止。")
            return

        self._select_tab(self.sim_page)
        self.pause_event.clear()
        self.stop_event.clear()
        self.is_simulating = True
        self._latest_logged_minute = -1
        self._set_progress_target(0)
        self.progress_text_var.set("0%")
        self.progress["value"] = 0
        self.status_var.set("正在运行")
        self.phase_var.set("已启动后台仿真线程，运行指标正在实时刷新。")
        self._reset_live_metrics(config.get("sim_duration_minutes", 0))
        self.log_text.delete("1.0", tk.END)
        self.log("开始仿真，界面已切换到运行页。")

        self.start_btn.configure(state="disabled")
        self.pause_btn.configure(state="normal")
        self.resume_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")

        self.sim_thread = threading.Thread(target=self._simulation_worker, daemon=True)
        self.sim_thread.start()

    def _simulation_worker(self):
        try:
            result_df, canteen_frames, meta = self.engine.simulate(
                self.config_data,
                sim_duration_minutes=self.config_data.get("sim_duration_minutes", 90),
                progress_callback=self._threadsafe_progress_update,
                pause_event=self.pause_event,
                stop_event=self.stop_event,
            )
            self.after(0, lambda: self._finish_simulation(result_df, canteen_frames, meta))
        except Exception as error:
            self.after(0, lambda: self._handle_simulation_error(error))

    def _threadsafe_progress_update(self, payload: dict):
        self.after(0, lambda data=payload: self._update_simulation_progress(data))

    def _update_simulation_progress(self, payload: dict):
        minute = int(payload.get("minute", 0)) + 1
        duration = int(payload.get("duration", 0))

        self._set_progress_target(float(payload.get("progress", 0.0)))
        self.live_vars["minute"].set(f"{minute} / {duration}")
        self.live_vars["queue"].set(str(int(payload.get("queue_length", 0))))
        self.live_vars["wait"].set(f"{float(payload.get('avg_waiting_time', 0.0)):.2f} 分钟")
        self.live_vars["served"].set(str(int(payload.get("total_students_served", 0))))
        self.live_vars["util"].set(f"{float(payload.get('window_utilization', 0.0)):.1f}%")
        self.live_vars["busiest"].set(str(payload.get("busiest_canteen") or "-"))
        self.phase_var.set(
            f"当前总队列 {payload.get('queue_length', 0)} 人，"
            f"最近等待 {float(payload.get('recent_waiting_time', 0.0)):.2f} 分钟，"
            f"最拥挤食堂 {payload.get('busiest_canteen') or '-'}。"
        )
        if minute == 1 or minute - self._latest_logged_minute >= 10 or minute == duration:
            self._latest_logged_minute = minute
            self.log(
                f"第 {minute} 分钟：队列 {payload.get('queue_length', 0)} 人，"
                f"平均等待 {float(payload.get('avg_waiting_time', 0.0)):.2f} 分钟，"
                f"完成就餐 {payload.get('total_students_served', 0)} 人。"
            )

    def _finish_simulation(self, df: pd.DataFrame, canteen_frames: dict[str, pd.DataFrame], meta: dict):
        self.is_simulating = False
        self.simulation_df = df
        self.canteen_records = canteen_frames
        self.simulation_meta = meta
        self.analysis_result = self.analyzer.analyze(df, self.config_data, canteen_frames, meta)

        self.start_btn.configure(state="normal")
        self.pause_btn.configure(state="disabled")
        self.resume_btn.configure(state="disabled")
        self.stop_btn.configure(state="disabled")

        stopped = meta.get("stopped_early", False)
        self.status_var.set("已停止" if stopped else "已完成")
        self.phase_var.set(
            "仿真已提前停止，结果页展示的是当前已完成部分。" if stopped
            else "仿真已结束，结果页已经生成完整的滚动内容。"
        )
        self._set_progress_target(100 if not stopped else self._progress_target)
        self.log("仿真已结束，正在生成结果页内容。")

        self.render_results()
        self._select_tab(self.result_page)

    def _handle_simulation_error(self, error: Exception):
        self.is_simulating = False
        self.start_btn.configure(state="normal")
        self.pause_btn.configure(state="disabled")
        self.resume_btn.configure(state="disabled")
        self.stop_btn.configure(state="disabled")
        self.status_var.set("运行失败")
        self.phase_var.set("仿真中断，请检查配置或控制台错误信息。")
        self.log(f"仿真失败：{error}")
        messagebox.showerror("仿真失败", str(error))

    def toggle_pause(self):
        if not self.is_simulating or self.pause_event.is_set():
            return
        self.pause_event.set()
        self.status_var.set("已暂停")
        self.phase_var.set("后台线程已暂停，点击继续可以恢复运行。")
        self.pause_btn.configure(state="disabled")
        self.resume_btn.configure(state="normal")
        self.log("仿真已暂停。")

    def resume_simulation(self):
        if not self.is_simulating:
            return
        self.pause_event.clear()
        self.status_var.set("正在运行")
        self.phase_var.set("仿真已恢复，运行指标将继续刷新。")
        self.pause_btn.configure(state="normal")
        self.resume_btn.configure(state="disabled")
        self.log("仿真已继续。")

    def stop_simulation(self):
        if not self.is_simulating:
            return
        self.stop_event.set()
        self.pause_event.clear()
        self.status_var.set("正在停止")
        self.phase_var.set("停止信号已发送，当前正在等待后台线程收尾。")
        self.pause_btn.configure(state="disabled")
        self.resume_btn.configure(state="disabled")
        self.log("已发送停止指令。")

    def _reset_live_metrics(self, duration: int):
        self.live_vars["minute"].set(f"0 / {int(duration)}")
        self.live_vars["queue"].set("0")
        self.live_vars["wait"].set("0.00 分钟")
        self.live_vars["served"].set("0")
        self.live_vars["util"].set("0.0%")
        self.live_vars["busiest"].set("-")

    def log(self, message: str):
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
