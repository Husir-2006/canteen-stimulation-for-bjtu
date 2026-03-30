import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from simulation_engine import SimulationEngine
import threading

class SimulationWindow(tk.Toplevel):
    def __init__(self, parent, config: dict):
        super().__init__(parent)
        self.title("北京交通大学就餐仿真系统 - 模拟运行中")
        self.geometry("900x700")
        self.config = config
        self.engine = SimulationEngine()
        self.is_running = True

        # 标题
        tk.Label(self, text="仿真引擎运行中...", font=("微软雅黑", 18, "bold")).pack(pady=10)

        # 进度条
        self.progress = ttk.Progressbar(self, length=800, mode="determinate")
        self.progress.pack(pady=10, padx=50)

        # 实时日志
        tk.Label(self, text="实时日志：", font=("微软雅黑", 12)).pack(anchor="w", padx=50)
        self.log_text = scrolledtext.ScrolledText(self, height=20, font=("Consolas", 11))
        self.log_text.pack(pady=10, padx=50, fill="both", expand=True)

        # 按钮
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=10)

        self.pause_btn = tk.Button(btn_frame, text="⏸ 暂停", width=12, font=("微软雅黑", 12),
                                   command=self.toggle_pause)
        self.pause_btn.pack(side="left", padx=10)

        tk.Button(btn_frame, text="❌ 停止并返回", width=15, font=("微软雅黑", 12), bg="#f44336", fg="white",
                  command=self.stop_simulation).pack(side="left", padx=10)

        # 启动仿真线程（防止界面卡死）
        self.thread = threading.Thread(target=self.run_simulation, daemon=True)
        self.thread.start()

    def log(self, message: str):
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.update_idletasks()

    def run_simulation(self):
        self.log("开始离散事件仿真（M/M/c 排队论）...")
        self.log(f"参数：到达率 {self.config['arrival_rate']} 人/分钟 | 窗口 {self.config['num_windows']} 个")

        # 模拟运行（分步更新界面）
        result_df = self.engine.simulate(self.config, sim_duration_minutes=60)

        # 仿真结束
        if self.is_running:
            self.log("✅ 仿真完成！正在生成统计数据...")
            self.progress["value"] = 100
            messagebox.showinfo("仿真完成", f"仿真结束！\n总服务学生：{result_df['total_students_served'].iloc[-1]}人\n平均等待时间：{result_df['avg_waiting_time'].iloc[-1]}分钟")
            # 后面第4步会跳转到结果界面，现在先返回配置界面
            self.after(500, self.destroy)

    def toggle_pause(self):
        # 简单实现，后续可扩展
        self.log("⏸ 暂停功能开发中...（当前为演示）")
        messagebox.showinfo("提示", "暂停功能已保留，实际仿真继续运行")

    def stop_simulation(self):
        self.is_running = False
        self.log("🛑 仿真已停止")
        self.destroy()