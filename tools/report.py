import json
from datetime import datetime
from tools.base import BaseTool
from data import get_provider
from prompt.tool_desc import TOOL_DESCRIPTIONS


_BASE_RATES_CNY = {
    "USD": 7.24,
    "EUR": 7.85,
    "MYR": 1.58,
}


class ReportTool(BaseTool):
    name = "get_report"
    description = TOOL_DESCRIPTIONS["get_report"]["description"]
    parameters = TOOL_DESCRIPTIONS["get_report"]["parameters"]

    def execute(self, period: str = "month") -> str:
        provider = get_provider()
        days = 7 if period == "week" else 30
        transactions = provider.get_transactions(days=days, status="arrived")

        by_platform = {}
        by_currency = {}
        total_fee = {}
        total_orders = 0

        for t in transactions:
            p = t.platform.value
            c = t.currency
            by_platform.setdefault(p, {"amount": 0, "count": 0, "fee": 0})
            by_platform[p]["amount"] += t.net_amount
            by_platform[p]["count"] += 1
            by_platform[p]["fee"] += t.fee

            by_currency.setdefault(c, 0)
            by_currency[c] += t.net_amount

            total_fee.setdefault(c, 0)
            total_fee[c] += t.fee

            total_orders += t.order_count

        for p in by_platform:
            by_platform[p]["amount"] = round(by_platform[p]["amount"], 2)
            by_platform[p]["fee"] = round(by_platform[p]["fee"], 2)

        for c in by_currency:
            by_currency[c] = round(by_currency[c], 2)
        for c in total_fee:
            total_fee[c] = round(total_fee[c], 2)

        total_cny = sum(
            by_currency.get(c, 0) * _BASE_RATES_CNY.get(c, 1)
            for c in by_currency
        )

        report = {
            "period": period,
            "period_label": "本周" if period == "week" else "本月",
            "total_transactions": len(transactions),
            "total_orders": total_orders,
            "total_cny_equivalent": round(total_cny, 2),
            "by_platform": by_platform,
            "by_currency": by_currency,
            "total_fee": total_fee,
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }

        return json.dumps(report, ensure_ascii=False)
