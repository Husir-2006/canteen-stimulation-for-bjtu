from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from config_module import build_default_config, save_config


class ConfigMixin:
    """Config page UI and all configuration read/write methods."""

    def _build_config_page(self):
        self.config_scroll = self._make_scrollable(self.config_page)
        body = self.config_scroll.inner

        row = tk.Frame(body, bg=self.colors["bg"])
        row.pack(fill="x")

        basic_card, basic_body = self._make_card(row, "核心参数", "散客分两档（下课前/下课后），下课人群按脉冲扩散时长均匀涌出。")
        basic_card.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=(0, 12))
        self._build_basic_form(basic_body)

        preset_card, preset_body = self._make_card(row, "快捷预设", "一键切换场景，也可以继续手动细调。")
        preset_card.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=(0, 12))
        self._build_presets(preset_body)

        table_row = tk.Frame(body, bg=self.colors["bg"])
        table_row.pack(fill="both", expand=True)

        building_card, building_body = self._make_card(
            table_row, "教学楼下课配置", "双击表格可直接编辑，支持添加、删除和恢复默认。"
        )
        building_card.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=(0, 12))
        self._build_building_table(building_body)

        canteen_card, canteen_body = self._make_card(
            table_row, "食堂资源配置", "窗口数、座位数都会参与分流与拥堵分析。"
        )
        canteen_card.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=(0, 12))
        self._build_canteen_table(canteen_body)

        action_card, action_body = self._make_card(
            body, "当前配置概览", "保存后会同步到本地配置文件，并作为本轮仿真的输入。"
        )
        action_card.pack(fill="x", pady=(0, 16))

        tk.Label(
            action_body, textvariable=self.config_overview_var,
            bg=self.colors["surface"], fg=self.colors["muted"],
            font=self.font_body, justify="left", anchor="w",
        ).pack(fill="x", pady=(0, 12))

        button_row = tk.Frame(action_body, bg=self.colors["surface"])
        button_row.pack(fill="x")
        ttk.Button(button_row, text="保存配置", style="Soft.TButton",
                   command=self.save_config_action).pack(side="left", padx=(0, 10))
        ttk.Button(button_row, text="恢复默认", style="Soft.TButton",
                   command=self.restore_defaults).pack(side="left", padx=(0, 10))
        ttk.Button(button_row, text="开始仿真", style="Accent.TButton",
                   command=self.start_simulation).pack(side="right")

    def _build_basic_form(self, parent):
        grid = tk.Frame(parent, bg=self.colors["surface"])
        grid.pack(fill="x")
        for index, (label_text, key, value_type) in enumerate(self.field_specs):
            row = index // 2
            column = (index % 2) * 2
            tk.Label(
                grid, text=label_text,
                bg=self.colors["surface"], fg=self.colors["text"], font=self.font_body,
            ).grid(row=row, column=column, sticky="w", padx=(0, 12), pady=10)

            entry = ttk.Entry(grid, width=18)
            entry.grid(row=row, column=column + 1, sticky="ew", padx=(0, 18), pady=10)
            entry.bind("<KeyRelease>", lambda _event: self.refresh_config_overview())
            self.entries[key] = entry

            if value_type is int:
                grid.grid_columnconfigure(column + 1, weight=1)

        tk.Label(
            parent,
            text=(
                "提示：散客率按【每食堂】计算，引擎会自动按食堂数放大；下课脉冲扩散越短、"
                "队列瞬时越陡；动画节奏越小仿真跑得越快。"
            ),
            bg=self.colors["surface"], fg=self.colors["muted"],
            font=self.font_small, anchor="w", justify="left",
        ).pack(fill="x", pady=(12, 0))

    def _build_presets(self, parent):
        for name, preset in self.preset_configs.items():
            ttk.Button(
                parent, text=name, style="Soft.TButton",
                command=lambda pn=name, d=preset: self.apply_preset(pn, d),
            ).pack(fill="x", pady=(0, 10))

        tk.Label(
            parent,
            text="附加功能：\n1. 结果页提供分钟级明细表。\n2. 可导出完整报告和 CSV。\n3. 运行页支持暂停、继续、停止。",
            bg=self.colors["surface"], fg=self.colors["muted"],
            font=self.font_body, justify="left", anchor="w",
        ).pack(fill="x", pady=(8, 0))

    def _build_building_table(self, parent):
        columns = ("building", "students", "end_times")
        headings = {"building": "教学楼", "students": "学生人数", "end_times": "下课时间 (分钟, 用逗号分隔)"}
        widths = {"building": 110, "students": 100, "end_times": 220}
        self.building_tree = self._make_config_table(
            parent, columns, headings, widths,
            add_cmd=self.add_building_row,
            del_cmd=self.remove_selected_building,
            reset_cmd=self.reset_building_rows,
        )

    def _build_canteen_table(self, parent):
        columns = ("canteen", "seats", "windows")
        headings = {"canteen": "食堂", "seats": "座位数", "windows": "窗口数"}
        widths = {"canteen": 150, "seats": 90, "windows": 90}
        self.canteen_tree = self._make_config_table(
            parent, columns, headings, widths,
            add_cmd=self.add_canteen_row,
            del_cmd=self.remove_selected_canteen,
            reset_cmd=self.reset_canteen_rows,
        )

    def _make_config_table(self, parent, columns, headings, widths,
                           add_cmd, del_cmd, reset_cmd) -> ttk.Treeview:
        toolbar = tk.Frame(parent, bg=self.colors["surface"])
        toolbar.pack(fill="x", pady=(0, 10))
        ttk.Button(toolbar, text="新增一行", style="Soft.TButton", command=add_cmd).pack(side="left", padx=(0, 8))
        ttk.Button(toolbar, text="删除选中", style="Soft.TButton", command=del_cmd).pack(side="left", padx=(0, 8))
        ttk.Button(toolbar, text="恢复默认", style="Soft.TButton", command=reset_cmd).pack(side="left")

        wrap = tk.Frame(parent, bg=self.colors["surface"])
        wrap.pack(fill="both", expand=True)

        tree = ttk.Treeview(wrap, columns=columns, show="headings", height=14)
        for key in columns:
            tree.heading(key, text=headings[key])
            tree.column(key, width=widths[key], anchor="center")

        scrollbar = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        tree.bind("<Double-1>", lambda event: self.edit_tree_cell(tree, event))
        return tree

    def _fill_entries_from_config(self):
        defaults = build_default_config()
        for _label, key, value_type in self.field_specs:
            if key not in self.entries:
                continue
            self.entries[key].delete(0, tk.END)
            value = self.config_data.get(key, defaults[key])
            self.entries[key].insert(0, str(int(value)) if value_type is int else str(value))

    def _populate_config_tables(self):
        self._populate_tree(
            self.building_tree,
            [(b.get("name", ""), b.get("students", 0),
              ",".join(str(v) for v in b.get("end_times", [])))
             for b in self.config_data.get("teaching_buildings", [])],
        )
        self._populate_tree(
            self.canteen_tree,
            [(c.get("name", ""), c.get("seats", 0), c.get("windows", 0))
             for c in self.config_data.get("canteens", [])],
        )

    @staticmethod
    def _populate_tree(tree: ttk.Treeview, rows):
        for item in tree.get_children():
            tree.delete(item)
        for row in rows:
            tree.insert("", "end", values=row)

    def edit_tree_cell(self, tree: ttk.Treeview, event):
        region = tree.identify("region", event.x, event.y)
        if region != "cell":
            return
        item_id = tree.identify_row(event.y)
        column_id = tree.identify_column(event.x)
        if not item_id or not column_id:
            return

        x, y, width, height = tree.bbox(item_id, column_id)
        column_index = int(column_id.replace("#", "")) - 1
        current_values = list(tree.item(item_id, "values"))
        if column_index >= len(current_values):
            return

        editor = ttk.Entry(tree)
        editor.insert(0, current_values[column_index])
        editor.place(x=x, y=y, width=width, height=height)
        editor.focus_set()

        def save_edit(_event=None):
            if not editor.winfo_exists():
                return
            current_values[column_index] = editor.get().strip()
            tree.item(item_id, values=current_values)
            editor.destroy()
            self.refresh_config_overview()

        editor.bind("<Return>", save_edit)
        editor.bind("<Escape>", lambda _event: editor.destroy())
        editor.bind("<FocusOut>", save_edit)

    def add_building_row(self):
        self.building_tree.insert("", "end", values=("新教学楼", 600, "60,80"))
        self.refresh_config_overview()

    def add_canteen_row(self):
        self.canteen_tree.insert("", "end", values=("新食堂", 500, 12))
        self.refresh_config_overview()

    def remove_selected_building(self):
        for item in self.building_tree.selection():
            self.building_tree.delete(item)
        self.refresh_config_overview()

    def remove_selected_canteen(self):
        for item in self.canteen_tree.selection():
            self.canteen_tree.delete(item)
        self.refresh_config_overview()

    def reset_building_rows(self):
        defaults = build_default_config()["teaching_buildings"]
        self._populate_tree(
            self.building_tree,
            [(b["name"], b["students"], ",".join(str(v) for v in b["end_times"])) for b in defaults],
        )
        self.refresh_config_overview()

    def reset_canteen_rows(self):
        defaults = build_default_config()["canteens"]
        self._populate_tree(
            self.canteen_tree,
            [(c["name"], c["seats"], c["windows"]) for c in defaults],
        )
        self.refresh_config_overview()

    def apply_preset(self, preset_name: str, preset_data: dict):
        for key, value in preset_data.items():
            if key in self.entries:
                self.entries[key].delete(0, tk.END)
                self.entries[key].insert(0, str(value))
        self.refresh_config_overview()
        self.log(f"已应用预设：{preset_name}")

    def restore_defaults(self):
        self.config_data = build_default_config()
        self._fill_entries_from_config()
        self._populate_config_tables()
        self.refresh_config_overview()
        self.log("已恢复默认配置。")

    def refresh_config_overview(self):
        try:
            config = self._collect_config_from_ui(save_to_disk=False, show_error=False)
            if config is None:
                return
            buildings = config["teaching_buildings"]
            canteens = config["canteens"]
            n_canteens = len(canteens)
            bg_lunch_total = config["background_rate_lunch_per_canteen"] * n_canteens
            bg_after_total = config["background_rate_after_per_canteen"] * n_canteens
            overview = (
                f"教学楼 {len(buildings)} 栋，食堂 {n_canteens} 个，"
                f"总下课学生 {sum(b['students'] for b in buildings)} 人，"
                f"总座位 {sum(c['seats'] for c in canteens)} 个，"
                f"总窗口 {sum(c['windows'] for c in canteens)} 个。\n"
                f"下课前散客 {config['background_rate_lunch_per_canteen']:.1f} 人/分钟/食堂"
                f"（全系统 {bg_lunch_total:.0f}），"
                f"下课后 {config['background_rate_after_per_canteen']:.1f} 人/分钟/食堂"
                f"（全系统 {bg_after_total:.0f}），"
                f"脉冲扩散 {int(config['pulse_spread_minutes'])} 分钟，"
                f"服务 {config['service_time']:.2f} 分钟/人，"
                f"仿真 {int(config['sim_duration_minutes'])} 分钟。"
            )
            self.config_overview_var.set(overview)
            self.header_caption_var.set(overview)
        except Exception:
            pass  # Live preview; transient parse errors during typing are expected

    def _collect_config_from_ui(self, save_to_disk: bool, show_error: bool = True):
        try:
            config = build_default_config()
            for _label, key, value_type in self.field_specs:
                raw = self.entries[key].get().strip()
                config[key] = value_type(float(raw)) if value_type is int else float(raw)

            buildings = []
            for item_id in self.building_tree.get_children():
                name, students, end_times = self.building_tree.item(item_id, "values")
                parsed_times = [int(v.strip()) for v in str(end_times).split(",") if v.strip()]
                buildings.append({
                    "name": str(name).strip() or "教学楼",
                    "students": int(float(students)),
                    "end_times": parsed_times or [60, 80],
                })
            if not buildings:
                raise ValueError("至少需要保留 1 栋教学楼。")

            canteens = []
            for item_id in self.canteen_tree.get_children():
                name, seats, windows = self.canteen_tree.item(item_id, "values")
                canteens.append({
                    "name": str(name).strip() or "食堂",
                    "seats": int(float(seats)),
                    "windows": int(float(windows)),
                })
            if not canteens:
                raise ValueError("至少需要保留 1 个食堂。")

            config["teaching_buildings"] = buildings
            config["canteens"] = canteens
            self.config_data = save_config(config) if save_to_disk else config
            return self.config_data
        except Exception as error:
            if show_error:
                messagebox.showerror("配置错误", f"请检查输入内容，当前无法保存或启动仿真。\n\n{error}")
            return None

    def save_config_action(self):
        config = self._collect_config_from_ui(save_to_disk=True)
        if config is not None:
            self.refresh_config_overview()
            self.log("配置已保存到 config.json。")
            messagebox.showinfo("保存成功", "新的配置已经保存。")
