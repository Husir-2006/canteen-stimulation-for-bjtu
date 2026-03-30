import tkinter as tk
from tkinter import ttk, messagebox
from config_module import load_config, save_config


class ConfigWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("北京交通大学就餐仿真系统 - 配置界面")
        self.geometry("800x600")
        self.resizable(False, False)

        self.config = load_config()

        # 标题
        tk.Label(self, text="北京交通大学就餐仿真配置", font=("微软雅黑", 20, "bold")).pack(pady=20)

        # 使用Frame让表单居中
        form_frame = tk.Frame(self)
        form_frame.pack(pady=10, padx=50, fill="both", expand=True)

        # 表单控件
        self.entries = {}
        row = 0

        fields = [
            ("学生到达率 (人/分钟)", "arrival_rate", "float"),
            ("窗口数量", "num_windows", "int"),
            ("每个窗口服务时间 (分钟/人)", "service_time", "float"),
            ("食堂座位数", "seats", "int"),
        ]

        for label_text, key, dtype in fields:
            tk.Label(form_frame, text=label_text + "：", font=("微软雅黑", 12)).grid(row=row, column=0, sticky="e",
                                                                                    pady=8, padx=10)
            entry = tk.Entry(form_frame, width=30, font=("微软雅黑", 12))
            entry.insert(0, str(self.config[key]))
            entry.grid(row=row, column=1, pady=8, padx=10)
            self.entries[key] = (entry, dtype)
            row += 1

        # 下课时间分布（用逗号分隔）
        tk.Label(form_frame, text="下课时间分布 (分钟，用逗号分隔)：", font=("微软雅黑", 12)).grid(row=row, column=0,
                                                                                                 sticky="e", pady=8,
                                                                                                 padx=10)
        self.class_times_entry = tk.Entry(form_frame, width=30, font=("微软雅黑", 12))
        self.class_times_entry.insert(0, ",".join(map(str, self.config["class_end_times"])))
        self.class_times_entry.grid(row=row, column=1, pady=8, padx=10)
        row += 1

        # 按钮区域
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=30)

        tk.Button(btn_frame, text="💾 保存配置", width=15, height=2, font=("微软雅黑", 12), bg="#4CAF50", fg="white",
                  command=self.save_config_cmd).pack(side="left", padx=15)

        tk.Button(btn_frame, text="🚀 开始模拟", width=15, height=2, font=("微软雅黑", 12), bg="#2196F3", fg="white",
                  command=self.start_simulation).pack(side="left", padx=15)

        tk.Button(btn_frame, text="❌ 退出", width=15, height=2, font=("微软雅黑", 12), bg="#f44336", fg="white",
                  command=self.quit).pack(side="left", padx=15)

    def save_config_cmd(self):
        """保存配置"""
        try:
            new_config = {}
            for key, (entry, dtype) in self.entries.items():
                value = entry.get().strip()
                if dtype == "int":
                    new_config[key] = int(value)
                elif dtype == "float":
                    new_config[key] = float(value)
                else:
                    new_config[key] = value

            # 处理下课时间
            times_str = self.class_times_entry.get().strip()
            new_config["class_end_times"] = [int(t.strip()) for t in times_str.split(",") if t.strip()]

            save_config(new_config)
            self.config = new_config
            messagebox.showinfo("成功", "配置已保存！")
        except Exception as e:
            messagebox.showerror("错误", f"输入格式错误：{e}")

    def start_simulation(self):
        """点击开始模拟 → 真正启动仿真界面"""
        self.save_config_cmd()  # 先保存配置
        try:
            from gui.simulation_window import SimulationWindow
            # 打开模拟运行窗口（模态）
            sim_window = SimulationWindow(self, self.config)
            self.wait_window(sim_window)   # 等待仿真窗口关闭后再继续
        except Exception as e:
            messagebox.showerror("错误", f"启动仿真失败：{e}")


if __name__ == "__main__":
    app = ConfigWindow()
    app.mainloop()