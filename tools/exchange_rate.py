import json
from datetime import datetime

from tools.base import BaseTool
from data.rate_provider import RateProvider
from data.models import RateTrend
from prompt.tool_desc import TOOL_DESCRIPTIONS


_FALLBACK_RATES = {
    "USD/CNY": 7.24,
    "EUR/CNY": 7.85,
    "MYR/CNY": 1.58,
}

_PAIRS = ["USD/CNY", "EUR/CNY", "MYR/CNY"]


class ExchangeRateTool(BaseTool):
    name = "get_exchange_rate"
    description = TOOL_DESCRIPTIONS["get_exchange_rate"]["description"]
    parameters = TOOL_DESCRIPTIONS["get_exchange_rate"]["parameters"]

    def execute(
        self, currency_pair: str | None = None, include_suggestion: bool = True
    ) -> str:
        provider = RateProvider()
        pairs = [currency_pair.upper()] if currency_pair else _PAIRS
        now = datetime.now()

        result = []
        for pair in pairs:
            rate = provider.get_rate(pair)
            if rate is None:
                rate = _FALLBACK_RATES.get(pair, 0)
                source = "fallback"
            else:
                source = "live"

            history = provider.get_history_rates(pair, days=7)
            avg_7d = sum(history) / len(history) if history else rate
            change_7d = round(rate - avg_7d, 4)

            if change_7d > 0.01:
                trend = RateTrend.UP
            elif change_7d < -0.01:
                trend = RateTrend.DOWN
            else:
                trend = RateTrend.STABLE

            item = {
                "currency_pair": pair,
                "current_rate": round(rate, 4),
                "trend": trend.value,
                "change_7d": change_7d,
                "avg_7d": round(avg_7d, 4),
                "source": source,
                "timestamp": now.strftime("%Y-%m-%d %H:%M"),
            }

            if include_suggestion:
                if rate > avg_7d * 1.005:
                    item["suggestion"] = "当前汇率高于7日均值，建议结汇60-80%"
                    item["confidence"] = "high"
                elif rate < avg_7d * 0.995:
                    item["suggestion"] = "当前汇率低于7日均值，建议观望或少量结汇"
                    item["confidence"] = "medium"
                else:
                    item["suggestion"] = "汇率波动不大，可分批结汇"
                    item["confidence"] = "low"

            result.append(item)

        return json.dumps(result, ensure_ascii=False)
