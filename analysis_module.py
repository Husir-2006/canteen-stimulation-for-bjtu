from __future__ import annotations

from datetime import datetime

import pandas as pd

# Suggestion thresholds — adjust here to tune all generated advice at once
_WAIT_HIGH = 10.0        # avg_wait (min) considered problematic
_WAIT_MEDIUM = 6.0       # avg_wait (min) entering sensitive range
_QUEUE_HIGH = 120        # max_queue considered severe
_QUEUE_MEDIUM = 60       # max_queue considered notable
_UTIL_HIGH = 88.0        # window utilization (%) near saturation
_UTIL_LOW = 55.0         # window utilization (%) indicating idle capacity
_SEAT_HIGH = 90.0        # seat saturation (%) considered overcrowded
_SERVICE_MIN = 92.0      # minimum acceptable service ratio (%)


class AnalysisModule:
    def analyze(
        self,
        df: pd.DataFrame,
        config: dict,
        canteen_records: dict[str, pd.DataFrame] | None = None,
        meta: dict | None = None,
    ) -> dict:
        if df is None or df.empty:
            return {
                "report": {},
                "summary": "暂无可分析的数据，请先运行仿真。",
                "per_canteen": [],
                "meta": meta or {},
            }

        total_minutes = int(len(df))
        total_served = int(df["total_students_served"].iloc[-1])
        total_arrived = int(df["total_students_arrived"].iloc[-1])
        avg_wait = float(df["avg_waiting_time"].mean())
        recent_wait = float(df["recent_waiting_time"].iloc[-1])
        max_queue = int(df["queue_length"].max())
        avg_util = float(df["window_utilization"].mean())
        peak_seat_saturation = float(df["seat_saturation"].max())
        peak_minute = int(df.loc[df["queue_length"].idxmax(), "time"])
        busiest_canteen = str(df["busiest_canteen"].mode().iloc[0]) if df["busiest_canteen"].notna().any() else "-"
        service_ratio = (total_served / total_arrived * 100.0) if total_arrived else 0.0

        report = {
            "仿真时长": f"{total_minutes} 分钟",
            "累计到达人数": f"{total_arrived} 人",
            "累计完成就餐": f"{total_served} 人",
            "整体完成率": f"{service_ratio:.1f}%",
            "平均等待时间": f"{avg_wait:.2f} 分钟",
            "最近等待时间": f"{recent_wait:.2f} 分钟",
            "最大排队长度": f"{max_queue} 人",
            "平均窗口利用率": f"{avg_util:.1f}%",
            "最高座位饱和度": f"{peak_seat_saturation:.1f}%",
            "最拥挤时刻": f"第 {peak_minute} 分钟",
            "最常见拥堵食堂": busiest_canteen,
        }

        per_canteen = self._build_canteen_summary(canteen_records or {})
        summary_lines = self._build_suggestions(
            avg_wait=avg_wait,
            max_queue=max_queue,
            avg_util=avg_util,
            service_ratio=service_ratio,
            busiest_canteen=busiest_canteen,
            peak_seat_saturation=peak_seat_saturation,
            per_canteen=per_canteen,
        )

        return {
            "report": report,
            "summary": "\n".join(f"• {line}" for line in summary_lines),
            "per_canteen": per_canteen,
            "timeseries": df.copy(),
            "meta": meta or {},
        }

    @staticmethod
    def _build_canteen_summary(canteen_records: dict[str, pd.DataFrame]) -> list[dict]:
        summary = []
        for name, frame in canteen_records.items():
            if frame is None or frame.empty:
                continue
            summary.append(
                {
                    "食堂": name,
                    "平均排队": round(frame["queue_length"].mean(), 2),
                    "峰值排队": int(frame["queue_length"].max()),
                    "平均窗口利用率": round(frame["window_utilization"].mean(), 1),
                    "峰值座位饱和度": round(frame["seat_saturation"].max(), 1),
                    "累计完成就餐": int(frame["served_total"].iloc[-1]),
                    "累计到达人数": int(frame["arrivals_total"].iloc[-1]),
                }
            )
        summary.sort(key=lambda item: item["峰值排队"], reverse=True)
        return summary

    @staticmethod
    def _build_suggestions(
        avg_wait: float,
        max_queue: int,
        avg_util: float,
        service_ratio: float,
        busiest_canteen: str,
        peak_seat_saturation: float,
        per_canteen: list[dict],
    ) -> list[str]:
        suggestions = []

        if avg_wait >= _WAIT_HIGH:
            suggestions.append("平均等待偏高，建议在高峰时段动态增加窗口并引导分流。")
        elif avg_wait >= _WAIT_MEDIUM:
            suggestions.append("等待时间已经进入敏感区间，适合优化错峰下课和热门食堂分流。")
        else:
            suggestions.append("当前等待时间控制较好，可以继续细化高峰分流策略。")

        if max_queue >= _QUEUE_HIGH:
            suggestions.append("排队峰值过高，建议把重点教学楼的下课时间再错开 5 到 10 分钟。")
        elif max_queue >= _QUEUE_MEDIUM:
            suggestions.append("高峰排队仍然明显，可在高峰窗口前提前开放备餐通道。")

        if avg_util >= _UTIL_HIGH:
            suggestions.append("窗口利用率接近上限，建议在高峰阶段开启弹性窗口。")
        elif avg_util <= _UTIL_LOW:
            suggestions.append("窗口存在闲置空间，可以把部分人流重新分配到空闲食堂。")

        if peak_seat_saturation >= _SEAT_HIGH:
            suggestions.append("座位饱和度偏高，建议补充堂食区或提高打包比例。")

        if service_ratio < _SERVICE_MIN:
            suggestions.append("仿真时段内未完全消化客流，建议延长高峰服务时长或增加服务能力。")

        if busiest_canteen and busiest_canteen != "-":
            suggestions.append(f"当前最拥挤的食堂是 {busiest_canteen}，适合重点做导流提示与窗口扩容。")

        if per_canteen:
            bottleneck = per_canteen[0]
            suggestions.append(
                f"{bottleneck['食堂']} 的峰值排队最高，为 {bottleneck['峰值排队']} 人，建议优先优化该点位。"
            )

        return suggestions

    def save_report(self, analysis_result: dict, filename: str | None = None) -> str:
        filename = filename or f"simulation_report_{datetime.now():%Y%m%d_%H%M%S}.txt"
        with open(filename, "w", encoding="utf-8") as file:
            file.write("食堂就餐仿真报告\n")
            file.write("=" * 64 + "\n\n")

            for key, value in analysis_result.get("report", {}).items():
                file.write(f"{key}: {value}\n")

            file.write("\n优化建议\n")
            file.write("-" * 64 + "\n")
            file.write(analysis_result.get("summary", "暂无建议") + "\n")

            per_canteen = analysis_result.get("per_canteen", [])
            if per_canteen:
                file.write("\n食堂明细\n")
                file.write("-" * 64 + "\n")
                for item in per_canteen:
                    file.write(
                        f"{item['食堂']}: 平均排队 {item['平均排队']} 人, "
                        f"峰值排队 {item['峰值排队']} 人, "
                        f"平均窗口利用率 {item['平均窗口利用率']}%\n"
                    )
        return filename

    def save_timeseries(self, df: pd.DataFrame, filename: str | None = None) -> str:
        filename = filename or f"simulation_timeseries_{datetime.now():%Y%m%d_%H%M%S}.csv"
        df.to_csv(filename, index=False, encoding="utf-8-sig")
        return filename

    def save_canteen_summary(self, per_canteen: list[dict], filename: str | None = None) -> str:
        filename = filename or f"simulation_canteen_summary_{datetime.now():%Y%m%d_%H%M%S}.csv"
        pd.DataFrame(per_canteen).to_csv(filename, index=False, encoding="utf-8-sig")
        return filename
