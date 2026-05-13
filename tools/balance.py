import json
from tools.base import BaseTool
from data import get_provider
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import BALANCE_NOT_FOUND


class BalanceTool(BaseTool):
    name = "get_balance"
    description = TOOL_DESCRIPTIONS["get_balance"]["description"]
    parameters = TOOL_DESCRIPTIONS["get_balance"]["parameters"]

    def execute(self, currency: str | None = None) -> str:
        provider = get_provider()
        balances = provider.get_balances(currency)
        if not balances:
            return json.dumps({"message": BALANCE_NOT_FOUND.format(currency=currency)}, ensure_ascii=False)

        result = []
        for b in balances:
            result.append({
                "currency": b.currency,
                "available": b.available,
                "frozen": b.frozen,
                "pending": b.pending,
                "total": b.total,
            })
        return json.dumps(result, ensure_ascii=False)
