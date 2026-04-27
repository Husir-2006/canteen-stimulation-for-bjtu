"""一次性自验证脚本：跑一次仿真，打印关键指标，比对预期区间。"""
from __future__ import annotations

import io
import sys

from config_module import build_default_config
from simulation_engine import SimulationEngine

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

config = build_default_config()
print("=== 配置 ===")
print(f"  仿真时长: {config['sim_duration_minutes']} 分钟")
print(f"  服务时长: {config['service_time']} 分钟/人")
print(
    f"  下课前散客率: {config['background_rate_lunch_per_canteen']} 人/分钟/食堂"
    f"（全系统 {config['background_rate_lunch_per_canteen'] * len(config['canteens']):.0f}）"
)
print(
    f"  下课后散客率: {config['background_rate_after_per_canteen']} 人/分钟/食堂"
    f"（全系统 {config['background_rate_after_per_canteen'] * len(config['canteens']):.0f}）"
)
print(f"  下课前散客集中时长: {config['pre_peak_minutes']} 分钟")
print(f"  下课脉冲扩散: {config['pulse_spread_minutes']} 分钟")
print(f"  下课学生去食堂比例: {config['to_canteen_ratio']}")

total_students = sum(b["students"] for b in config["teaching_buildings"])
total_pulses = sum(len(b["end_times"]) for b in config["teaching_buildings"])
total_windows = sum(c["windows"] for c in config["canteens"])
total_seats = sum(c["seats"] for c in config["canteens"])
print(f"  教学楼总人数: {total_students}（共 {total_pulses} 次下课脉冲）")
print(f"  食堂总窗口: {total_windows}，总座位: {total_seats}")

config["tick_sleep"] = 0  # 加速

engine = SimulationEngine()
df, canteen_frames, meta = engine.simulate(config)

print()
print("=== 全局指标 ===")
print(f"  累计到达人数: {meta['total_arrivals']}")
print(f"  累计就餐人数: {meta['total_served']}")
completion = meta["total_served"] / meta["total_arrivals"] * 100
print(f"  完成率: {completion:.1f}%")
print(f"  平均等待时间: {df['avg_waiting_time'].iloc[-1]:.2f} 分钟")
print(f"  最大瞬时队列: {df['queue_length'].max()} 人（全系统）")
print(f"  平均瞬时队列: {df['queue_length'].mean():.1f} 人")
print(f"  平均窗口利用率: {df['window_utilization'].mean():.1f}%")

print()
print("=== 各食堂峰值队列 ===")
for name, frame in canteen_frames.items():
    peak = frame["queue_length"].max()
    avg = frame["queue_length"].mean()
    util = frame["window_utilization"].mean()
    served = frame["served_total"].iloc[-1]
    print(f"  {name}: 峰值 {peak} 人，均值 {avg:.1f} 人，平均利用率 {util:.1f}%，就餐 {served} 人")

print()
print("=== 时间线（每 15 分钟采样）===")
for minute in range(0, len(df), 15):
    row = df.iloc[minute]
    print(
        f"  t={minute:3d}min: 到达 {row['minute_arrivals']:3d}（脉冲 {row['burst_arrivals']:3d}）"
        f"，全系统队列 {row['queue_length']:4d}，等待 {row['avg_waiting_time']:.1f}min"
        f"，利用率 {row['window_utilization']:.0f}%"
    )

print()
print("=== 预期对照 ===")
print(f"  累计到达 ≈ {total_students * config['to_canteen_ratio']:.0f}（脉冲）+ "
      f"{config['background_rate_lunch_per_canteen'] * len(config['canteens']) * config['pre_peak_minutes']:.0f}（下课前散客）+ "
      f"{config['background_rate_after_per_canteen'] * len(config['canteens']) * (config['sim_duration_minutes'] - 60):.0f}（下课后散客）")
expected_total = (
    total_students * config["to_canteen_ratio"]
    + config["background_rate_lunch_per_canteen"]
    * len(config["canteens"])
    * config["pre_peak_minutes"]
    + config["background_rate_after_per_canteen"]
    * len(config["canteens"])
    * (config["sim_duration_minutes"] - 60)
)
print(f"  预期总到达 ≈ {expected_total:.0f} 人")
print(f"  实际总到达 = {meta['total_arrivals']} 人，差异 {(meta['total_arrivals'] / expected_total - 1) * 100:+.1f}%")
