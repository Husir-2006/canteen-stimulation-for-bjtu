from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class ResultMixin:
    """Result page UI and all result rendering / export methods."""

    def _build_result_page(self):
        self.result_scroll = self._make_scrollable(self.result_page)
        body = self.result_scroll.inner

        self.result_header_card, self.result_header_body = self._make_card(
            body, "仿真结果总览", "结果区域已经改为完整可滚动布局，右侧滚动条始终可用。"
        )
        self.result_header_card.pack(fill="x", pady=(0, 12))
        self._build_result_header(self.result_header_body)

        self.metric_row = tk.Frame(body, bg=self.colors["bg"])
        self.metric_row.pack(fill="x")

        self.report_card, self.report_body = self._make_card(body, "核心指标清单", "全部关键指标都会集中显示在这里。")
        self.report_card.pack(fill="x", pady=(12, 12))

        self.chart_card, self.chart_body = self._make_card(body, "趋势图表", "折线图和对比图都按新的浅玻璃风格重新绘制。")
        self.chart_card.pack(fill="both", expand=True, pady=(0, 12))

        self.suggestion_card, self.suggestion_body = self._make_card(body, "优化建议", "建议会基于当前仿真指标自动生成。")
        self.suggestion_card.pack(fill="x", pady=(0, 12))

        self.canteen_card, self.canteen_body = self._make_card(body, "食堂分项分析", "展示每个食堂的累计人数、排队峰值和利用率。")
        self.canteen_card.pack(fill="x", pady=(0, 12))

        self.detail_card, self.detail_body = self._make_card(body, "分钟级完整明细", "支持滚动查看每一分钟的关键结果，避免信息被截断。")
        self.detail_card.pack(fill="both", expand=True, pady=(0, 16))

    def _build_result_header(self, parent):
        text_block = tk.Frame(parent, bg=self.colors["surface"])
        text_block.pack(side="left", fill="both", expand=True)
        tk.Label(text_block, textvariable=self.result_headline_var,
                 bg=self.colors["surface"], fg=self.colors["text"],
                 font=self.font_section, anchor="w").pack(fill="x")
        tk.Label(text_block, textvariable=self.result_subheadline_var,
                 bg=self.colors["surface"], fg=self.colors["muted"],
                 font=self.font_body, justify="left", anchor="w",
                 wraplength=650).pack(fill="x", pady=(8, 0))

        button_wrap = tk.Frame(parent, bg=self.colors["surface"])
        button_wrap.pack(side="right", padx=(20, 0))
        for text, cmd in [
            ("导出报告", self.export_report),
            ("导出 CSV", self.export_csv),
            ("返回配置", self.back_to_config),
        ]:
            ttk.Button(button_wrap, text=text, style="Soft.TButton", command=cmd).pack(fill="x", pady=(0, 8))
        ttk.Button(button_wrap, text="重新仿真", style="Accent.TButton",
                   command=self.rerun_simulation).pack(fill="x")

    # ── Render ────────────────────────────────────────────────────────────────

    def render_results(self):
        if not self.analysis_result or self.simulation_df is None or self.simulation_df.empty:
            self._render_result_placeholder()
            return

        self.result_headline_var.set("完整结果已经生成")
        stopped = self.simulation_meta.get("stopped_early")
        prefix = "当前显示的是提前停止时已经生成的结果。" if stopped else "支持滚动查看全部结果。"
        self.result_subheadline_var.set(f"{prefix} 统计、图表、建议、食堂明细和分钟级明细都已展开显示。")

        self._clear_result_sections()
        self._render_metric_cards()
        self._render_report_table()
        self._render_charts()
        self._render_suggestions()
        self._render_canteen_table()
        self._render_timeseries_table()
        self.result_scroll.scroll_to_top()

    def _render_result_placeholder(self):
        self.result_headline_var.set("结果将在仿真完成后自动生成")
        self.result_subheadline_var.set("当前结果页已支持完整滚动浏览和右侧滚动条。")
        self._clear_result_sections()
        tk.Label(
            self.report_body,
            text="尚未生成结果。运行仿真后，这里会显示完整指标清单、图表、建议和分钟级明细。",
            bg=self.colors["surface"], fg=self.colors["muted"],
            font=self.font_body, justify="left", anchor="w", wraplength=900,
        ).pack(fill="x")

    def _render_metric_cards(self):
        if self.analysis_result is None:
            return
        report = self.analysis_result["report"]
        items = [
            ("平均等待", report.get("平均等待时间", "-"), self.colors["accent"]),
            ("最大队列", report.get("最大排队长度", "-"), "#4F8CFF"),
            ("完成率", report.get("整体完成率", "-"), self.colors["accent_alt"]),
            ("利用率", report.get("平均窗口利用率", "-"), self.colors["warning"]),
        ]
        for title, value, tint in items:
            card = tk.Frame(self.metric_row, bg=self.colors["surface"],
                            highlightbackground=self.colors["border"], highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=6, pady=2)
            tk.Frame(card, bg=tint, height=4).pack(fill="x")
            inner = tk.Frame(card, bg=self.colors["surface"])
            inner.pack(fill="both", expand=True, padx=18, pady=16)
            tk.Label(inner, text=title, bg=self.colors["surface"], fg=self.colors["muted"],
                     font=self.font_small).pack(anchor="w")
            tk.Label(inner, text=value, bg=self.colors["surface"], fg=self.colors["text"],
                     font=self.font_metric).pack(anchor="w", pady=(6, 0))

    def _render_report_table(self):
        if self.analysis_result is None:
            return
        _, tree = self._make_scrolled_treeview(
            self.report_body, columns=["metric", "value"], height=10,
            col_widths={"metric": 240, "value": 260},
            headings={"metric": "指标", "value": "结果"},
        )
        tree.column("metric", anchor="w")
        for key, value in self.analysis_result["report"].items():
            tree.insert("", "end", values=(key, value))

    def _render_charts(self):
        if self.analysis_result is None or self.simulation_df is None:
            return
        row = tk.Frame(self.chart_body, bg=self.colors["surface"])
        row.pack(fill="both", expand=True)
        left = tk.Frame(row, bg=self.colors["surface"])
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        right = tk.Frame(row, bg=self.colors["surface"])
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))
        self._embed_figure(left, self._create_trend_figure(self.simulation_df))
        self._embed_figure(right, self._create_canteen_figure(self.analysis_result.get("per_canteen", [])))

    @staticmethod
    def _style_chart_axis(axis) -> None:
        axis.set_facecolor("#F8FBFF")
        axis.grid(True, axis="y", alpha=0.18)
        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)
        axis.spines["left"].set_color("#D0DAEA")
        axis.spines["bottom"].set_color("#D0DAEA")

    def _create_trend_figure(self, df: pd.DataFrame) -> Figure:
        figure = Figure(figsize=(7.2, 4.6), dpi=100, facecolor=self.colors["surface"])
        ax_wait = figure.add_subplot(211)
        ax_flow = figure.add_subplot(212)
        for ax in (ax_wait, ax_flow):
            self._style_chart_axis(ax)

        times = df["time"]
        ax_wait.plot(times, df["avg_waiting_time"], color=self.colors["accent"], linewidth=2.6, label="平均等待")
        ax_wait.plot(times, df["recent_waiting_time"], color="#6DB6FF", linewidth=1.8, label="最近等待")
        ax_wait.fill_between(times, df["avg_waiting_time"].to_numpy(), color="#DCEEFF", alpha=0.55)  # type: ignore[arg-type]
        ax_wait.set_title("等待时间趋势", fontsize=12, pad=10)
        ax_wait.set_ylabel("分钟")
        ax_wait.legend(frameon=False, loc="upper left")

        ax_flow.plot(times, df["queue_length"], color="#4A7CFF", linewidth=2.4, label="队列长度")
        ax_flow.plot(times, df["window_utilization"], color=self.colors["accent_alt"], linewidth=1.8, label="利用率")
        ax_flow.fill_between(times, df["queue_length"].to_numpy(), color="#E3ECFF", alpha=0.6)  # type: ignore[arg-type]
        ax_flow.set_title("队列与利用率趋势", fontsize=12, pad=10)
        ax_flow.set_xlabel("仿真时间 / 分钟")
        ax_flow.set_ylabel("人数 / %")
        ax_flow.legend(frameon=False, loc="upper left")

        figure.tight_layout(pad=1.4)
        return figure

    def _create_canteen_figure(self, per_canteen: list[dict]) -> Figure:
        figure = Figure(figsize=(7.2, 4.6), dpi=100, facecolor=self.colors["surface"])
        ax_left = figure.add_subplot(121)
        ax_right = figure.add_subplot(122)
        for ax in (ax_left, ax_right):
            self._style_chart_axis(ax)

        names = [item["食堂"] for item in per_canteen]
        ax_left.bar(names, [item["峰值排队"] for item in per_canteen], color="#CFE3FF", edgecolor="#7CA8FF")
        ax_left.set_title("各食堂峰值排队", fontsize=12, pad=10)
        ax_left.set_ylabel("人数")
        ax_left.tick_params(axis="x", rotation=32)

        ax_right.bar(names, [item["平均窗口利用率"] for item in per_canteen], color="#DDF5E5", edgecolor="#64C788")
        ax_right.set_title("各食堂平均利用率", fontsize=12, pad=10)
        ax_right.set_ylabel("%")
        ax_right.tick_params(axis="x", rotation=32)

        figure.tight_layout(pad=1.4)
        return figure

    def _embed_figure(self, parent, figure: Figure):
        canvas = FigureCanvasTkAgg(figure, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        self._chart_figures.append(figure)
        self._chart_canvases.append(canvas)

    def _destroy_old_charts(self):
        for canvas in self._chart_canvases:
            canvas.get_tk_widget().destroy()
        for figure in self._chart_figures:
            figure.clear()
        self._chart_canvases.clear()
        self._chart_figures.clear()

    def _make_scrolled_treeview(
        self, parent, columns: list[str], height: int,
        col_widths: dict | None = None, headings: dict | None = None,
    ) -> tuple[tk.Frame, ttk.Treeview]:
        wrapper = tk.Frame(parent, bg=self.colors["surface"])
        wrapper.pack(fill="x")
        tree = ttk.Treeview(wrapper, columns=columns, show="headings", height=height)
        for col in columns:
            tree.heading(col, text=(headings or {}).get(col, col))
            tree.column(col, width=(col_widths or {}).get(col, 130), anchor="center")
        scrollbar = ttk.Scrollbar(wrapper, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="x", expand=True)
        scrollbar.pack(side="right", fill="y")
        return wrapper, tree

    def _clear_result_sections(self) -> None:
        for container in (
            self.metric_row, self.report_body, self.chart_body,
            self.suggestion_body, self.canteen_body, self.detail_body,
        ):
            for widget in container.winfo_children():
                widget.destroy()
        self._destroy_old_charts()

    def _render_suggestions(self):
        if self.analysis_result is None:
            return
        wrapper = tk.Frame(self.suggestion_body, bg=self.colors["surface_soft"])
        wrapper.pack(fill="x")
        scrollbar = ttk.Scrollbar(wrapper, orient="vertical")
        text = tk.Text(
            wrapper, height=8, wrap="word",
            bg=self.colors["surface_soft"], fg=self.colors["text"],
            relief="flat", borderwidth=0, font=self.font_body,
            padx=12, pady=12, yscrollcommand=scrollbar.set,
        )
        scrollbar.configure(command=text.yview)
        text.insert("1.0", self.analysis_result.get("summary", "暂无建议"))
        text.configure(state="disabled")
        text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _render_canteen_table(self):
        if self.analysis_result is None:
            return
        rows = self.analysis_result.get("per_canteen", [])
        if not rows:
            tk.Label(self.canteen_body, text="当前没有可展示的食堂分项数据。",
                     bg=self.colors["surface"], fg=self.colors["muted"],
                     font=self.font_body).pack(anchor="w")
            return
        columns = list(rows[0].keys())
        _, tree = self._make_scrolled_treeview(self.canteen_body, columns=columns, height=9)
        for row in rows:
            tree.insert("", "end", values=[row[col] for col in columns])

    def _render_timeseries_table(self):
        if self.analysis_result is None:
            return
        df: pd.DataFrame | None = self.analysis_result.get("timeseries")
        if df is None or df.empty:
            tk.Label(self.detail_body, text="当前没有可展示的分钟级结果。",
                     bg=self.colors["surface"], fg=self.colors["muted"],
                     font=self.font_body).pack(anchor="w")
            return

        wrapper = tk.Frame(self.detail_body, bg=self.colors["surface"])
        wrapper.pack(fill="both", expand=True)
        columns = list(df.columns)
        tree = ttk.Treeview(wrapper, columns=columns, show="headings", height=14)
        for col in columns:
            tree.heading(col, text=self._friendly_column_name(col))
            tree.column(col, width=128, anchor="center")

        v_scroll = ttk.Scrollbar(wrapper, orient="vertical", command=tree.yview)
        h_scroll = ttk.Scrollbar(wrapper, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        tree.grid(row=0, column=0, sticky="nsew")
        v_scroll.grid(row=0, column=1, sticky="ns")
        h_scroll.grid(row=1, column=0, sticky="ew")
        wrapper.grid_rowconfigure(0, weight=1)
        wrapper.grid_columnconfigure(0, weight=1)

        float_cols = set(df.select_dtypes(include="float").columns)
        for row in df.itertuples(index=False):
            values = [round(v, 2) if col in float_cols else v
                      for col, v in zip(columns, row)]
            tree.insert("", "end", values=values)

    @staticmethod
    def _friendly_column_name(column: str) -> str:
        names = {
            "time": "分钟", "minute_arrivals": "基础到达", "burst_arrivals": "下课爆发",
            "queue_length": "总队列", "avg_waiting_time": "平均等待",
            "recent_waiting_time": "最近等待", "window_utilization": "窗口利用率",
            "seat_saturation": "座位饱和度", "total_students_served": "累计完成",
            "total_students_arrived": "累计到达", "busiest_canteen": "最拥挤食堂",
        }
        return names.get(column, column)

    # ── Export ────────────────────────────────────────────────────────────────

    def export_report(self):
        if not self.analysis_result:
            messagebox.showinfo("暂无结果", "请先运行一次仿真，再导出报告。")
            return
        filename = self.analyzer.save_report(self.analysis_result)
        self.log(f"已导出文本报告：{filename}")
        messagebox.showinfo("导出成功", f"文本报告已生成：\n{filename}")

    def export_csv(self):
        if not self.analysis_result or self.simulation_df is None:
            messagebox.showinfo("暂无结果", "请先运行一次仿真，再导出 CSV。")
            return
        ts_file = self.analyzer.save_timeseries(self.simulation_df)
        cs_file = self.analyzer.save_canteen_summary(self.analysis_result.get("per_canteen", []))
        self.log(f"已导出 CSV：{ts_file} / {cs_file}")
        messagebox.showinfo("导出成功", f"CSV 已生成：\n{ts_file}\n{cs_file}")

    def back_to_config(self):
        self._select_tab(self.config_page)

    def rerun_simulation(self):
        self._select_tab(self.sim_page)
        self.start_simulation()
