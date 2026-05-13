import json
from tools.base import BaseTool
from data.rate_provider import RateProvider
from prompt.tool_desc import TOOL_DESCRIPTIONS


class ExchangeStrategyTool(BaseTool):
    name = "exchange_strategy"
    description = TOOL_DESCRIPTIONS["exchange_strategy"]["description"]
    parameters = TOOL_DESCRIPTIONS["exchange_strategy"]["parameters"]

    def execute(
        self,
        action: str = "ma_signal",
        currency_pair: str = "USD/CNY",
        amount: float = 0,
        batches: int = 3,
        target_rate: float = 0,
    ) -> str:
        provider = RateProvider()
        pair = currency_pair.upper()

        if action == "ma_signal":
            return self._ma_signal(provider, pair)
        elif action == "target_check":
            return self._target_check(provider, pair, target_rate)
        elif action == "batch_simulate":
            return self._batch_simulate(provider, pair, amount, batches)
        else:
            return json.dumps({"error": f"unknown action: {action}"}, ensure_ascii=False)

    def _ma_signal(self, provider: RateProvider, pair: str) -> str:
        history = provider.get_history_rates(pair, days=30)
        current = provider.get_rate(pair)

        if not current:
            return json.dumps({"error": "unable to get current rate"}, ensure_ascii=False)

        if len(history) < 5:
            history = history + [current] * (5 - len(history))

        ma5 = sum(history[-5:]) / 5
        ma20 = sum(history[-20:]) / len(history[-20:]) if len(history) >= 5 else ma5

        if ma5 > ma20 * 1.002:
            signal = "golden_cross"
            signal_cn = "金叉（短期均线上穿长期均线）"
            advice = "汇率短期走强，建议抓住机会结汇"
        elif ma5 < ma20 * 0.998:
            signal = "death_cross"
            signal_cn = "死叉（短期均线下穿长期均线）"
            advice = "汇率短期走弱，建议观望等待回升"
        else:
            signal = "neutral"
            signal_cn = "中性（均线交织）"
            advice = "趋势不明朗，建议分批小额结汇"

        result = {
            "pair": pair,
            "current_rate": round(current, 4),
            "ma5": round(ma5, 4),
            "ma20": round(ma20, 4),
            "signal": signal,
            "signal_cn": signal_cn,
            "advice": advice,
            "data_points": len(history),
        }
        return json.dumps(result, ensure_ascii=False)

    def _target_check(self, provider: RateProvider, pair: str, target: float) -> str:
        current = provider.get_rate(pair)
        if not current:
            return json.dumps({"error": "unable to get current rate"}, ensure_ascii=False)

        reached = current >= target if target > 0 else False
        diff = round(current - target, 4) if target > 0 else 0
        diff_pct = round((diff / target) * 100, 2) if target > 0 else 0

        result = {
            "pair": pair,
            "current_rate": round(current, 4),
            "target_rate": target,
            "reached": reached,
            "diff": diff,
            "diff_percent": f"{diff_pct}%",
        }

        if reached:
            result["message"] = f"已达到目标汇率 {target}！当前 {round(current, 4)}，建议立即结汇"
        elif diff > 0:
            result["message"] = f"当前汇率已超过目标 {abs(diff)}，可以结汇"
        else:
            result["message"] = f"距离目标还差 {abs(diff)}（{abs(diff_pct)}%），继续观望"

        return json.dumps(result, ensure_ascii=False)

    def _batch_simulate(
        self, provider: RateProvider, pair: str, amount: float, batches: int
    ) -> str:
        current = provider.get_rate(pair)
        if not current:
            return json.dumps({"error": "unable to get current rate"}, ensure_ascii=False)

        if amount <= 0:
            return json.dumps({"error": "please provide amount > 0"}, ensure_ascii=False)

        history = provider.get_history_rates(pair, days=30)
        avg_rate = sum(history) / len(history) if history else current

        one_shot_cny = round(amount * current, 2)

        batch_amount = amount / batches
        volatility = abs(current - avg_rate) if avg_rate else 0.02
        batch_rates = []
        batch_total = 0
        for i in range(batches):
            simulated_rate = current + (volatility * (i - batches // 2) * 0.3)
            batch_rates.append(round(simulated_rate, 4))
            batch_total += batch_amount * simulated_rate

        batch_total = round(batch_total, 2)
        diff = round(batch_total - one_shot_cny, 2)

        result = {
            "pair": pair,
            "amount": amount,
            "current_rate": round(current, 4),
            "one_shot": {
                "cny_amount": one_shot_cny,
                "rate": round(current, 4),
            },
            "batch": {
                "batches": batches,
                "per_batch": round(batch_amount, 2),
                "simulated_rates": batch_rates,
                "total_cny": batch_total,
            },
            "comparison": {
                "difference": diff,
                "better": "batch" if batch_total > one_shot_cny else "one_shot",
                "note": "分批结汇可平滑汇率波动风险，但无法保证收益更高",
            },
        }
        return json.dumps(result, ensure_ascii=False)
