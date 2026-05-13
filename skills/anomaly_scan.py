import json
from tools.base import get_tool
from prompt.templates import ANOMALY_REPORT_TEMPLATE


def run_anomaly_scan(days: int = 7) -> str:
    """异常扫描与预警：调用 alert 工具并格式化"""
    alert_tool = get_tool("check_alerts")
    alert_data = alert_tool.execute(days=days)

    report_prompt = ANOMALY_REPORT_TEMPLATE.format(alert_data=alert_data)
    return report_prompt
