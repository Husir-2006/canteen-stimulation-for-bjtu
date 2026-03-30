import json
import os

# 默认配置（与设计规格说明书一致）
DEFAULT_CONFIG = {
    "arrival_rate": 20.0,      # 学生到达率（人/分钟）
    "num_windows": 5,          # 窗口数量
    "service_time": 2.0,       # 每个窗口服务时间（分钟/人）
    "seats": 100,              # 食堂座位数
    "class_end_times": [480, 540, 600]  # 下课时间（分钟，从0点开始，例如480=8:00）
}

CONFIG_FILE = "config.json"

def load_config():
    """加载配置，如果没有则使用默认值"""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return DEFAULT_CONFIG.copy()

def save_config(config: dict):
    """保存配置到JSON文件"""
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=4)
    print("✅ 配置已保存到 config.json")