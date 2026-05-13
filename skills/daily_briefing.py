import json
from tools.base import get_tool
from prompt.templates import DAILY_BRIEFING_TEMPLATE


def run_daily_briefing() -> str:
    """每日收款简报：组合调用 balance + transactions + alert 工具"""
    balance_tool = get_tool("get_balance")
    tx_tool = get_tool("get_transactions")
    alert_tool = get_tool("check_alerts")

    balance_data = balance_tool.execute()
    transaction_data = tx_tool.execute(days=1)
    alert_data = alert_tool.execute(days=7)

    briefing_prompt = DAILY_BRIEFING_TEMPLATE.format(
        balance_data=balance_data,
        transaction_data=transaction_data,
        alert_data=alert_data,
    )
    return briefing_prompt
