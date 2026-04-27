from __future__ import annotations

import json
import os
import sys
from copy import deepcopy


def _config_path() -> str:
    """Return absolute path to config.json, next to exe when frozen."""
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "config.json")


CONFIG_FILE = _config_path()

DEFAULT_BUILDINGS = [
    {"name": "思东", "students": 800, "end_times": [80, 100]},
    {"name": "思西", "students": 800, "end_times": [80, 100]},
    {"name": "逸夫", "students": 800, "end_times": [80, 100]},
    {"name": "思源", "students": 800, "end_times": [60, 80]},
    {"name": "九教", "students": 800, "end_times": [60, 80]},
    {"name": "学活", "students": 800, "end_times": [60, 80]},
    {"name": "机械", "students": 800, "end_times": [60, 80]},
    {"name": "体育", "students": 800, "end_times": [40, 60]},
]

DEFAULT_CANTEENS = [
    {"name": "学活食堂", "seats": 3000, "windows": 38},
    {"name": "明湖餐厅", "seats": 1100, "windows": 25},
    {"name": "学四食堂", "seats": 600, "windows": 16},
    {"name": "嘉园餐厅", "seats": 350, "windows": 10},
    {"name": "东区食堂", "seats": 500, "windows": 13},
    {"name": "学苑餐厅", "seats": 450, "windows": 16},
]

DEFAULT_CONFIG = {
    "arrival_rate": 20.0,
    "service_time": 0.55,
    "sim_duration_minutes": 90,
    "peak_multiplier": 1.35,
    "burst_ratio": 0.35,
    "tick_sleep": 0.025,
    "teaching_buildings": DEFAULT_BUILDINGS,
    "canteens": DEFAULT_CANTEENS,
}


def build_default_config() -> dict:
    return deepcopy(DEFAULT_CONFIG)


def _to_float(value, fallback: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return float(fallback)


def _to_int(value, fallback: int) -> int:
    return int(_to_float(value, fallback))


def _normalize_buildings(raw_buildings, fallback_times=None) -> list[dict]:
    if isinstance(raw_buildings, list) and raw_buildings:
        normalized = []
        for index, item in enumerate(raw_buildings):
            if not isinstance(item, dict):
                continue
            name = str(item.get("name") or f"教学楼{index + 1}")
            students = max(1, _to_int(item.get("students"), 800))
            end_times = item.get("end_times") or fallback_times or [60, 80]
            normalized_times = []
            for raw_time in end_times:
                try:
                    normalized_times.append(int(raw_time))
                except (TypeError, ValueError):
                    continue
            normalized.append(
                {
                    "name": name,
                    "students": students,
                    "end_times": normalized_times or [60, 80],
                }
            )
        if normalized:
            return normalized

    times = fallback_times or [60, 80]
    return [{"name": "教学楼A", "students": 800, "end_times": list(times)}]


def _normalize_canteens(raw_canteens, fallback_windows=None, fallback_seats=None) -> list[dict]:
    if isinstance(raw_canteens, list) and raw_canteens:
        normalized = []
        for index, item in enumerate(raw_canteens):
            if not isinstance(item, dict):
                continue
            normalized.append(
                {
                    "name": str(item.get("name") or f"食堂{index + 1}"),
                    "seats": max(1, _to_int(item.get("seats"), fallback_seats or 500)),
                    "windows": max(1, _to_int(item.get("windows"), fallback_windows or 12)),
                }
            )
        if normalized:
            return normalized

    return [
        {
            "name": "主食堂",
            "seats": max(1, _to_int(fallback_seats, 500)),
            "windows": max(1, _to_int(fallback_windows, 12)),
        }
    ]


def merge_with_defaults(config: dict | None) -> dict:
    merged = build_default_config()
    if not isinstance(config, dict):
        return merged

    merged["arrival_rate"] = max(0.1, _to_float(config.get("arrival_rate"), merged["arrival_rate"]))
    merged["service_time"] = max(0.1, _to_float(config.get("service_time"), merged["service_time"]))
    merged["sim_duration_minutes"] = max(
        30,
        _to_int(config.get("sim_duration_minutes"), merged["sim_duration_minutes"]),
    )
    merged["peak_multiplier"] = max(
        1.0,
        _to_float(config.get("peak_multiplier"), merged["peak_multiplier"]),
    )
    merged["burst_ratio"] = min(
        1.0,
        max(0.05, _to_float(config.get("burst_ratio"), merged["burst_ratio"])),
    )
    merged["tick_sleep"] = min(
        0.2,
        max(0.0, _to_float(config.get("tick_sleep"), merged["tick_sleep"])),
    )

    fallback_times = config.get("class_end_times")
    merged["teaching_buildings"] = _normalize_buildings(
        config.get("teaching_buildings"),
        fallback_times=fallback_times,
    )
    merged["canteens"] = _normalize_canteens(
        config.get("canteens"),
        fallback_windows=config.get("num_windows"),
        fallback_seats=config.get("seats"),
    )
    return merged


def load_config() -> dict:
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as file:
                return merge_with_defaults(json.load(file))
        except (OSError, ValueError, TypeError):
            pass
    return build_default_config()


def save_config(config: dict) -> dict:
    merged = merge_with_defaults(config)
    with open(CONFIG_FILE, "w", encoding="utf-8") as file:
        json.dump(merged, file, ensure_ascii=False, indent=4)
    return merged
