from abc import ABC, abstractmethod
from datetime import datetime
from data.models import Transaction, WalletBalance, ExchangeRate


class DataProvider(ABC):
    """数据层抽象接口，所有数据访问通过此接口"""

    @abstractmethod
    def get_transactions(
        self, days: int = 7, platform: str | None = None, status: str | None = None
    ) -> list[Transaction]:
        ...

    @abstractmethod
    def get_balances(self, currency: str | None = None) -> list[WalletBalance]:
        ...

    @abstractmethod
    def get_exchange_rates(self, pair: str | None = None) -> list[ExchangeRate]:
        ...

    @abstractmethod
    def get_today_transactions(self) -> list[Transaction]:
        ...
