from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


# Term -> short caption + full explanation. Used in metric cards and glossary.
METRIC_GLOSSARY: list[tuple[str, str, str]] = [
    ("基础到达", "该分钟新到达食堂的总人数",
     "minute_arrivals · 当前分钟内进入任意食堂排队的全部人数 = 散客 + 下课脉冲。单位：人/分钟。"),
    ("下课爆发", "由教学楼下课触发的瞬时学生数",
     "burst_arrivals · 是基础到达的子集，仅统计教学楼 end_time 触发、按 pulse_spread_minutes 均匀扩散涌出的学生。"),
    ("总队列", "全食堂排队人数之和（瞬时）",
     "queue_length · 当前时刻所有食堂队列长度的合计，刻画瞬时拥堵；脉冲期会陡增，10–15 分钟内消化。"),
    ("平均等待", "已完成学生的平均等待时长",
     "avg_waiting_time · 从仿真开始至今、所有已完成就餐学生从入队到开始服务的平均时长。单位：分钟。"),
    ("最近等待", "最近 60 分钟服务学生的平均等待",
     "recent_waiting_time · 滚动窗口（默认 60 分钟）内被服务学生的平均等待，反映当前体验，对峰值更敏感。"),
    ("窗口利用率", "正在服务的窗口占比",
     "window_utilization · 当前正在为学生提供服务的窗口数 ÷ 总窗口数。100% = 满载，长期 100% 即产能不足。"),
    ("座位饱和度", "队列长度 / 总座位数",
     "seat_saturation · 占座压力的代理指标，按队列长度除以总座位数，超过 100% 截断。"),
    ("累计完成", "自仿真开始已完成就餐总人数",
     "total_students_served · 仿真启动后被服务完毕的学生累加。"),
    ("累计到达", "自仿真开始已到达总人数",
     "total_students_arrived · 仿真启动后进入任一食堂的学生累加（含正在排队）。"),
    ("最拥挤食堂", "当前瞬时排队最长的食堂",
     "busiest_canteen · 用于实时定位拥堵热点。"),
    ("散客 background", "非下课时段陆续来吃饭的人",
     "包括宿舍党、错峰党、教师等。按【每食堂每分钟】配置，下课前/下课后两档。"),
    ("下课脉冲 pulse", "教学楼下课触发的瞬时学生流",
     "在 end_time 后的 pulse_spread_minutes 分钟内均匀放出，模拟学生陆续从教学楼走到食堂的过程。"),
]


class ResultMixin:
    """Result page UI and all result rendering / export methods."""

    def _build_result_page(self):
        self.result_scroll = self._make_scrollable(self.result_page)
        body = self.result_scroll.inner

        self.result_header_card, self.result_header_body = self._make_card(
            body, "仿真结果总览",
            "下方依次是：核心指标卡片 → 指标术语说明 → 完整指标清单 → 趋势图 → 优化建议 → 食堂分项 → 分钟级明细。",
        )
        self.result_header_card.pack(fill="x", pady=(0, 12))
        self._build_result_header(self.result_header_body)

        self.metric_row = tk.Frame(body, bg=self.colors["bg"])
        self.metric_row.pack(fill="x")

        self.glossary_card, self.glossary_body = self._make_card(
            body, "指标说明",
            "下方所有图表和表格用到的术语都在这里：每条都标注了内部字段名（如 minute_arrivals），方便对照 CSV 导出。",
        )
        self.glossary_card.pack(fill="x", pady=(12, 12))
        self._render_glossary()

        self.report_card, self.report_body = self._make_card(body, "核心指标清单", "全部关键指标都会集中显示在这里。")
        self.report_card.pack(fill="x", pady=(0, 12))

        self.chart_card, self.chart_body = self._make_card(
            body, "趋势图表",
            "上图：平均/最近等待时间随仿真分钟变化；下图：全食堂总队列长度与平均窗口利用率叠加显示。",
        )
        self.chart_card.pack(fill="both", expand=True, pady=(0, 12))

        self.suggestion_card, self.suggestion_body = self._make_card(
            body, "优化建议", "基于当前仿真指标自动生成（增减窗口、错峰下课等可执行建议）。"
        )
        self.suggestion_card.pack(fill="x", pady=(0, 12))

        self.canteen_card, self.canteen_body = self._make_card(
            body, "食堂分项分析", "每行一个食堂，包含累计就餐、峰值排队、平均利用率等横向对照指标。"
        )
        self.canteen_card.pack(fill="x", pady=(0, 12))

        self.detail_card, self.detail_body = self._make_card(
            body, "分钟级完整明细",
            "每行 = 一个仿真分钟。列名含义请对照上方【指标说明】卡片，导出 CSV 时使用英文字段名。",
        )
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
            ("平均等待", report.get("平均等待时间", "-"), self.colors["accent"],
             "已完成学生从入队到开始服务的平均时长（仿真全程）"),
            ("最大队列", report.get("最大排队长度", "-"), "#4F8CFF",
             "全食堂瞬时排队人数之和的历史峰值（脉冲期出现）"),
            ("完成率", report.get("整体完成率", "-"), self.colors["accent_alt"],
             "累计完成 ÷ 累计到达，100% = 仿真结束前所有人都吃到了"),
            ("利用率", report.get("平均窗口利用率", "-"), self.colors["warning"],
             "仿真全程窗口的平均忙碌占比，越高说明产能越紧张"),
        ]
        for title, value, tint, hint in items:
            outer = tk.Frame(self.metric_row, bg=self.colors["bg"])
            outer.pack(side="left", fill="both", expand=True, padx=6, pady=2)
            shadow_br = tk.Frame(outer, bg=self.colors["shadow"])
            shadow_br.pack(fill="both", expand=True, padx=(0, 3), pady=(0, 3))
            highlight_tl = tk.Frame(shadow_br, bg=self.colors["surface_soft"])
            highlight_tl.pack(fill="both", expand=True, padx=(0, 1), pady=(0, 1))
            card = tk.Frame(highlight_tl, bg=self.colors["surface"])
            card.pack(fill="both", expand=True, padx=(1, 0), pady=(1, 0))

            tk.Frame(card, bg=tint, height=4).pack(fill="x")
            inner = tk.Frame(card, bg=self.colors["surface"])
            inner.pack(fill="both", expand=True, padx=20, pady=18)
            tk.Label(inner, text=title, bg=self.colors["surface"], fg=self.colors["muted"],
                     font=self.font_small).pack(anchor="w")
            tk.Label(inner, text=value, bg=self.colors["surface"], fg=self.colors["text"],
                     font=self.font_metric).pack(anchor="w", pady=(6, 0))
            tk.Label(inner, text=hint, bg=self.colors["surface"], fg=self.colors["muted"],
                     font=self.font_small, wraplength=240, justify="left", anchor="w").pack(
                anchor="w", fill="x", pady=(8, 0))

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
        axis.set_facecolor("#FAFBFC")
        axis.grid(True, axis="y", alpha=0.22, color="#D1D8E0", linestyle="-", linewidth=0.6)
        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)
        axis.spines["left"].set_color("#D1D8E0")
        axis.spines["bottom"].set_color("#D1D8E0")
        axis.tick_params(colors="#6B7280", labelsize=9)

    def _create_trend_figure(self, df: pd.DataFrame) -> Figure:
        figure = Figure(figsize=(7.2, 4.6), dpi=100, facecolor=self.colors["surface"])
        ax_wait = figure.add_subplot(211)
        ax_flow = figure.add_subplot(212)
        for ax in (ax_wait, ax_flow):
            self._style_chart_axis(ax)

        times = df["time"]
        ax_wait.plot(times, df["avg_waiting_time"], color=self.colors["accent"], linewidth=2.6, label="平均等待")
        ax_wait.plot(times, df["recent_waiting_time"], color="#93C5FD", linewidth=1.8, label="最近等待")
        ax_wait.fill_between(times, df["avg_waiting_time"].to_numpy(), color="#DBEAFE", alpha=0.55)  # type: ignore[arg-type]
        ax_wait.set_title("等待时间趋势", fontsize=12, pad=10)
        ax_wait.set_ylabel("分钟")
        ax_wait.legend(frameon=False, loc="upper left")

        ax_flow.plot(times, df["queue_length"], color=self.colors["accent"], linewidth=2.4, label="队列长度")
        ax_flow.plot(times, df["window_utilization"], color=self.colors["accent_alt"], linewidth=1.8, label="利用率")
        ax_flow.fill_between(times, df["queue_length"].to_numpy(), color="#DBEAFE", alpha=0.6)  # type: ignore[arg-type]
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
        ax_left.bar(names, [item["峰值排队"] for item in per_canteen], color="#DBEAFE", edgecolor="#3B82F6")
        ax_left.set_title("各食堂峰值排队", fontsize=12, pad=10)
        ax_left.set_ylabel("人数")
        ax_left.tick_params(axis="x", rotation=32)

        ax_right.bar(names, [item["平均窗口利用率"] for item in per_canteen], color="#D1FAE5", edgecolor="#10B981")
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

    def _render_glossary(self):
        """Render the term-definition list in a 2-column responsive grid."""
        for widget in self.glossary_body.winfo_children():
            widget.destroy()

        grid = tk.Frame(self.glossary_body, bg=self.colors["surface"])
        grid.pack(fill="x")
        grid.grid_columnconfigure(0, weight=1, uniform="g")
        grid.grid_columnconfigure(1, weight=1, uniform="g")

        for index, (term, short, full) in enumerate(METRIC_GLOSSARY):
            row = index // 2
            col = index % 2
            self._build_glossary_pill(grid, term, short, full).grid(
                row=row, column=col, sticky="nsew", padx=(0 if col == 0 else 8, 8 if col == 0 else 0),
                pady=6,
            )

    def _build_glossary_pill(self, parent, term: str, short: str, full: str) -> tk.Frame:
        """A single glossary entry styled as a soft inset chip."""
        wrapper = tk.Frame(parent, bg=self.colors["surface"])
        chip = tk.Frame(wrapper, bg=self.colors["surface_soft"])
        chip.pack(fill="x", padx=0, pady=0)

        # Accent vertical bar on the left
        tk.Frame(chip, bg=self.colors["accent"], width=3).pack(side="left", fill="y")

        body = tk.Frame(chip, bg=self.colors["surface_soft"])
        body.pack(side="left", fill="both", expand=True, padx=14, pady=12)

        header = tk.Frame(body, bg=self.colors["surface_soft"])
        header.pack(fill="x")
        tk.Label(header, text=term, bg=self.colors["surface_soft"], fg=self.colors["text"],
                 font=(self.font_body[0], self.font_body[1], "bold")).pack(side="left")
        tk.Label(header, text=" · " + short, bg=self.colors["surface_soft"],
                 fg=self.colors["muted"], font=self.font_small).pack(side="left")

        tk.Label(body, text=full, bg=self.colors["surface_soft"], fg=self.colors["muted"],
                 font=self.font_small, wraplength=520, justify="left", anchor="w").pack(
            anchor="w", fill="x", pady=(4, 0))
        return wrapper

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
