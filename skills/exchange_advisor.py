import json
from tools.base import get_tool
from prompt.templates import EXCHANGE_ADVICE_TEMPLATE


def run_exchange_advisor(currency: str | None = None) -> str:
    """结汇决策顾问：组合调用 exchange_rate + exchange_strategy + balance"""
    rate_tool = get_tool("get_exchange_rate")
    strategy_tool = get_tool("exchange_strategy")
    balance_tool = get_tool("get_balance")

    pair = f"{currency}/CNY" if currency else None
    rate_data = rate_tool.execute(currency_pair=pair, include_suggestion=True)
    balance_data = balance_tool.execute(currency=currency)

    target_pair = pair or "USD/CNY"
    ma_signal = strategy_tool.execute(action="ma_signal", currency_pair=target_pair)

    advice_prompt = EXCHANGE_ADVICE_TEMPLATE.format(
        rate_data=rate_data,
        balance_data=balance_data,
        strategy_data=ma_signal,
    )
    return advice_prompt
