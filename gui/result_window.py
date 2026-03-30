import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from analysis_module import AnalysisModule


class ResultWindow(tk.Toplevel):
    def __init__(self, parent, df: pd.DataFrame, config: dict):
        super().__init__(parent)
        self.title("北京交通大学就餐仿真系统 - 仿真结果")
        self.geometry("1100x750")
        self.df = df
        self.config = config
        self.analysis = AnalysisModule()

        self.analysis_result = self.analysis.analyze(df, config)

        # 标题
        tk.Label(self, text="仿真结果与优化建议", font=("微软雅黑", 18, "bold")).pack(pady=15)

        # 左右布局
        main_frame = tk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # 左侧：统计表格
        left_frame = tk.Frame(main_frame, width=400)
        left_frame.pack(side="left", fill="y", padx=(0, 10))
        tk.Label(left_frame, text="统计数据", font=("微软雅黑", 14)).pack(anchor="w", pady=5)

        self.create_stats_table(left_frame)

        # 右侧：图表
        right_frame = tk.Frame(main_frame)
        right_frame.pack(side="right", fill="both", expand=True)
        tk.Label(right_frame, text="等待时间与队列长度变化", font=("微软雅黑", 14)).pack(anchor="w", pady=5)

        self.create_plot(right_frame)

        # 优化建议区域
        suggest_frame = tk.Frame(self)
        suggest_frame.pack(fill="x", padx=20, pady=15)
        tk.Label(suggest_frame, text="优化建议", font=("微软雅黑", 14, "bold"), fg="blue").pack(anchor="w")

        text = tk.Text(suggest_frame, height=6, font=("微软雅黑", 11))
        text.pack(fill="x", pady=5)
        text.insert("1.0", self.analysis_result["summary"])
        text.config(state="disabled")

        # 底部按钮
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=15)

        tk.Button(btn_frame, text="📊 导出报告", width=15, height=2, bg="#4CAF50", fg="white",
                  command=self.export_report).pack(side="left", padx=10)

        tk.Button(btn_frame, text="🔄 重新配置", width=15, height=2,
                  command=self.back_to_config).pack(side="left", padx=10)

        tk.Button(btn_frame, text="❌ 关闭", width=15, height=2, bg="#f44336", fg="white",
                  command=self.destroy).pack(side="left", padx=10)

    def create_stats_table(self, parent):
        tree = ttk.Treeview(parent, columns=("指标", "数值"), show="headings", height=10)
        tree.heading("指标", text="指标")
        tree.heading("数值", text="数值")
        tree.column("指标", width=180)
        tree.column("数值", width=150)
        tree.pack(pady=5)

        for key, value in self.analysis_result["report"].items():
            tree.insert("", "end", values=(key, value))

    def create_plot(self, parent):
        fig, ax = plt.subplots(figsize=(7, 5))
        ax.plot(self.df["time"], self.df["avg_waiting_time"], label="平均等待时间", color="red", linewidth=2)
        ax.plot(self.df["time"], self.df["queue_length"], label="队列长度", color="blue", linewidth=2)
        ax.set_xlabel("仿真时间 (分钟)")
        ax.set_ylabel("数值")
        ax.set_title("就餐过程动态变化")
        ax.legend()
        ax.grid(True, alpha=0.3)

        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def export_report(self):
        filename = self.analysis.save_report(self.analysis_result)
        messagebox.showinfo("导出成功", f"报告已保存为：\n{filename}")

    def back_to_config(self):
        self.destroy()
        # 返回到配置界面（如果需要更复杂逻辑可扩展）
        messagebox.showinfo("返回", "已返回配置界面，可重新设置参数")