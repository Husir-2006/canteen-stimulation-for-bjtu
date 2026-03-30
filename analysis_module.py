import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime


class AnalysisModule:
    def analyze(self, df: pd.DataFrame, config: dict):
        """数据分析与优化建议"""
        if df.empty:
            return {"report": "无仿真数据", "suggestions": ["无数据可分析"]}

        # 基础统计
        avg_wait = df['avg_waiting_time'].mean()
        max_queue = df['queue_length'].max()
        avg_util = df['window_utilization'].mean()
        total_served = df['total_students_served'].iloc[-1]

        # 生成报告
        report = {
            "总仿真时长": f"{len(df)} 分钟",
            "总服务学生数": f"{int(total_served)} 人",
            "平均等待时间": f"{avg_wait:.2f} 分钟",
            "最大队列长度": f"{max_queue} 人",
            "平均窗口利用率": f"{avg_util:.1f}%"
        }

        # 优化建议
        suggestions = []
        if avg_wait > 8:
            suggestions.append("⚠️ 平均等待时间过长，建议增加1-2个打饭窗口")
        elif avg_wait > 5:
            suggestions.append("建议适当增加窗口或优化服务流程")
        else:
            suggestions.append("✅ 当前配置下就餐效率较好")

        if max_queue > 15:
            suggestions.append("队列拥堵严重，建议错峰下课或增加窗口")

        if avg_util > 85:
            suggestions.append("窗口利用率过高，建议增加窗口数量")
        elif avg_util < 40:
            suggestions.append("窗口利用率较低，可适当减少窗口或增加到达率")

        # 生成简单建议总结
        summary = "\n".join([f"• {s}" for s in suggestions])

        return {
            "report": report,
            "suggestions": suggestions,
            "summary": summary,
            "df": df
        }

    def save_report(self, analysis_result: dict, filename=None):
        """保存报告到文件"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"simulation_report_{timestamp}.txt"

        with open(filename, "w", encoding="utf-8") as f:
            f.write("北京交通大学就餐仿真系统 - 仿真报告\n")
            f.write("=" * 50 + "\n\n")
            for k, v in analysis_result["report"].items():
                f.write(f"{k}: {v}\n")
            f.write("\n优化建议:\n")
            f.write(analysis_result["summary"])

        print(f"✅ 报告已保存: {filename}")
        return filename