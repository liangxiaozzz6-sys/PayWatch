from datetime import datetime, timedelta
from data.provider import DataProvider
from data.models import Transaction, WalletBalance, ExchangeRate, Platform, TransactionStatus, RateTrend
from data.mock import MockDataStore


class MockProvider(DataProvider):
    """基于内存 Mock 数据的实现"""

    def __init__(self):
        self._store = MockDataStore()

    def get_transactions(
        self, days: int = 7, platform: str | None = None, status: str | None = None
    ) -> list[Transaction]:
        return self._store.get_transactions(days, platform, status)

    def get_balances(self, currency: str | None = None) -> list[WalletBalance]:
        return self._store.get_balances(currency)

    def get_exchange_rates(self, pair: str | None = None) -> list[ExchangeRate]:
        return self._store.get_exchange_rate(pair)

    def get_today_transactions(self) -> list[Transaction]:
        return self._store.get_today_transactions()
