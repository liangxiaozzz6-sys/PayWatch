import json
from tools.base import BaseTool
from data import get_provider
from prompt.tool_desc import TOOL_DESCRIPTIONS


class TransactionsTool(BaseTool):
    name = "get_transactions"
    description = TOOL_DESCRIPTIONS["get_transactions"]["description"]
    parameters = TOOL_DESCRIPTIONS["get_transactions"]["parameters"]

    def execute(
        self, days: int = 7, platform: str | None = None, status: str | None = None
    ) -> str:
        provider = get_provider()
        transactions = provider.get_transactions(days, platform, status)

        result = []
        for t in transactions:
            result.append({
                "id": t.id,
                "platform": t.platform.value,
                "store": t.store_name,
                "currency": t.currency,
                "amount": t.amount,
                "fee": t.fee,
                "net_amount": t.net_amount,
                "status": t.status.value,
                "expected_date": t.expected_date.strftime("%Y-%m-%d"),
                "actual_date": t.actual_date.strftime("%Y-%m-%d") if t.actual_date else None,
                "order_count": t.order_count,
            })

        summary = {
            "total_count": len(result),
            "total_amount": {},
            "transactions": result[:20],
        }
        for t in result:
            cur = t["currency"]
            summary["total_amount"][cur] = summary["total_amount"].get(cur, 0) + t["net_amount"]

        for cur in summary["total_amount"]:
            summary["total_amount"][cur] = round(summary["total_amount"][cur], 2)

        return json.dumps(summary, ensure_ascii=False)
