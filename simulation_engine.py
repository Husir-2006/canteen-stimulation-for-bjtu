import random
import numpy as np
import pandas as pd
from collections import deque
import time

class SimulationEngine:
    def simulate(self, config: dict, sim_duration_minutes: int = 60):
        """
        离散事件仿真引擎（M/M/c 排队论模型）
        使用 NumPy 生成泊松到达过程
        """
        arrival_rate = config.get("arrival_rate", 20.0)      # λ (人/分钟)
        num_windows = config.get("num_windows", 5)           # c 服务窗口数
        service_time = config.get("service_time", 2.0)       # 平均服务时间（分钟/人）
        mu = 1.0 / service_time                              # 服务率 μ

        # 模拟数据记录
        data = []
        queue = deque()                                      # 等待队列
        servers_busy_until = [0] * num_windows               # 每个窗口下次空闲时刻
        waiting_times = []
        current_time = 0

        print(f"🚀 仿真开始：{arrival_rate}人/分钟，{num_windows}个窗口，服务时间{service_time}分钟")

        for t in range(sim_duration_minutes):
            # 1. 学生到达（泊松分布）—— 使用 numpy
            arrivals = np.random.poisson(arrival_rate)
            for _ in range(arrivals):
                queue.append(t)  # 记录到达时间

            # 2. 窗口服务
            for i in range(num_windows):
                if servers_busy_until[i] <= t and queue:
                    arrival_t = queue.popleft()
                    wait = t - arrival_t
                    waiting_times.append(wait)
                    # 服务时长（指数分布）
                    service_duration = random.expovariate(mu)
                    servers_busy_until[i] = t + max(1, int(service_duration))

            # 3. 每分钟记录一次状态
            current_queue = len(queue)
            avg_wait = sum(waiting_times) / len(waiting_times) if waiting_times else 0.0

            data.append({
                "time": t,
                "queue_length": current_queue,
                "avg_waiting_time": round(avg_wait, 2),
                "window_utilization": round((sum(1 for x in servers_busy_until if x > t) / num_windows) * 100, 1),
                "total_students_served": len(waiting_times)
            })

            # 让界面看到进度（每10分钟模拟慢一点）
            if t % 10 == 0:
                time.sleep(0.08)

        df = pd.DataFrame(data)
        print("✅ 仿真完成！共服务学生", len(waiting_times), "人")
        return df