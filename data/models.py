from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class Platform(Enum):
    AMAZON_US = "Amazon US"
    AMAZON_EU = "Amazon EU"
    SHOPEE_MY = "Shopee MY"


class TransactionStatus(Enum):
    PENDING = "pending"
    ARRIVED = "arrived"
    ABNORMAL = "abnormal"


class RateTrend(Enum):
    UP = "up"
    DOWN = "down"
    STABLE = "stable"


@dataclass
class Transaction:
    id: str
    platform: Platform
    store_name: str
    currency: str
    amount: float
    fee: float
    net_amount: float
    status: TransactionStatus
    expected_date: datetime
    actual_date: datetime | None = None
    order_count: int = 0


@dataclass
class WalletBalance:
    currency: str
    available: float
    frozen: float
    pending: float

    @property
    def total(self) -> float:
        return self.available + self.frozen + self.pending


@dataclass
class ExchangeRate:
    currency_pair: str
    rate: float
    timestamp: datetime
    trend: RateTrend
    change_7d: float = 0.0


@dataclass
class ExchangeRecord:
    id: str
    from_currency: str
    to_currency: str
    amount: float
    rate: float
    cny_amount: float
    timestamp: datetime
