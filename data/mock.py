import random
from datetime import datetime, timedelta
from data.models import (
    Transaction, WalletBalance, ExchangeRate, ExchangeRecord,
    Platform, TransactionStatus, RateTrend,
)

random.seed(42)

_STORES = {
    Platform.AMAZON_US: {"name": "ShawnTech US Store", "currency": "USD"},
    Platform.AMAZON_EU: {"name": "ShawnTech EU Store", "currency": "EUR"},
    Platform.SHOPEE_MY: {"name": "ShawnTech MY Shop", "currency": "MYR"},
}

_FEE_RATES = {
    "USD": 0.007,
    "EUR": 0.008,
    "MYR": 0.01,
}

_BASE_RATES = {
    "USD/CNY": 7.24,
    "EUR/CNY": 7.85,
    "MYR/CNY": 1.58,
}


def _generate_transactions(days: int = 30) -> list[Transaction]:
    transactions = []
    now = datetime.now()
    tx_id = 1000

    for day_offset in range(days, 0, -1):
        date = now - timedelta(days=day_offset)
        for platform, info in _STORES.items():
            if random.random() < 0.4:
                continue
            currency = info["currency"]
            amount = round(random.uniform(500, 8000), 2)
            fee = round(amount * _FEE_RATES[currency], 2)
            net = round(amount - fee, 2)

            if day_offset <= 3:
                status = random.choice(
                    [TransactionStatus.PENDING, TransactionStatus.ARRIVED]
                )
            else:
                status = TransactionStatus.ARRIVED

            if random.random() < 0.03:
                status = TransactionStatus.ABNORMAL

            actual = date if status == TransactionStatus.ARRIVED else None
            expected = date + timedelta(days=random.randint(0, 2))

            transactions.append(Transaction(
                id=f"TX{tx_id}",
                platform=platform,
                store_name=info["name"],
                currency=currency,
                amount=amount,
                fee=fee,
                net_amount=net,
                status=status,
                expected_date=expected,
                actual_date=actual,
                order_count=random.randint(10, 200),
            ))
            tx_id += 1

    return transactions


def _generate_balances() -> list[WalletBalance]:
    return [
        WalletBalance(currency="USD", available=12580.50, frozen=0, pending=3200.00),
        WalletBalance(currency="EUR", available=4320.80, frozen=500.00, pending=1890.00),
        WalletBalance(currency="MYR", available=18500.00, frozen=0, pending=5120.00),
    ]


def _generate_exchange_rates() -> list[ExchangeRate]:
    now = datetime.now()
    rates = []
    for pair, base_rate in _BASE_RATES.items():
        fluctuation = random.uniform(-0.03, 0.03)
        rate = round(base_rate + fluctuation, 4)
        trend = (
            RateTrend.UP if fluctuation > 0.01
            else RateTrend.DOWN if fluctuation < -0.01
            else RateTrend.STABLE
        )
        rates.append(ExchangeRate(
            currency_pair=pair,
            rate=rate,
            timestamp=now,
            trend=trend,
            change_7d=round(fluctuation, 4),
        ))
    return rates


class MockDataStore:
    """Mock 数据单例，模拟连连支付 API 返回的数据"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_data()
        return cls._instance

    def _init_data(self):
        self.transactions = _generate_transactions(30)
        self.balances = _generate_balances()
        self.exchange_rates = _generate_exchange_rates()

    def get_transactions(
        self, days: int = 7, platform: str | None = None, status: str | None = None
    ) -> list[Transaction]:
        now = datetime.now()
        cutoff = now - timedelta(days=days)
        results = [
            t for t in self.transactions if t.expected_date >= cutoff
        ]
        if platform:
            results = [t for t in results if t.platform.value == platform]
        if status:
            results = [t for t in results if t.status.value == status]
        return results

    def get_balances(self, currency: str | None = None) -> list[WalletBalance]:
        if currency:
            return [b for b in self.balances if b.currency == currency.upper()]
        return self.balances

    def get_exchange_rate(self, pair: str | None = None) -> list[ExchangeRate]:
        if pair:
            return [r for r in self.exchange_rates if r.currency_pair == pair.upper()]
        return self.exchange_rates

    def get_today_transactions(self) -> list[Transaction]:
        today = datetime.now().date()
        return [
            t for t in self.transactions
            if t.actual_date and t.actual_date.date() == today
               or t.expected_date.date() == today
        ]
