"""数据模型测试"""
from datetime import datetime
from data.models import (
    Transaction, WalletBalance, ExchangeRate, ExchangeRecord,
    Platform, TransactionStatus, RateTrend,
)


class TestEnums:
    def test_platform_values(self):
        assert Platform.AMAZON_US.value == "Amazon US"
        assert Platform.AMAZON_EU.value == "Amazon EU"
        assert Platform.SHOPEE_MY.value == "Shopee MY"

    def test_transaction_status_values(self):
        assert TransactionStatus.PENDING.value == "pending"
        assert TransactionStatus.ARRIVED.value == "arrived"
        assert TransactionStatus.ABNORMAL.value == "abnormal"

    def test_rate_trend_values(self):
        assert RateTrend.UP.value == "up"
        assert RateTrend.DOWN.value == "down"
        assert RateTrend.STABLE.value == "stable"


class TestWalletBalance:
    def test_total_calculation(self):
        b = WalletBalance(currency="USD", available=1000.0, frozen=200.0, pending=300.0)
        assert b.total == 1500.0

    def test_total_with_zeros(self):
        b = WalletBalance(currency="EUR", available=500.0, frozen=0, pending=0)
        assert b.total == 500.0

    def test_total_all_zero(self):
        b = WalletBalance(currency="MYR", available=0, frozen=0, pending=0)
        assert b.total == 0.0


class TestTransaction:
    def test_creation(self):
        t = Transaction(
            id="TX001",
            platform=Platform.AMAZON_US,
            store_name="Test Store",
            currency="USD",
            amount=1000.0,
            fee=7.0,
            net_amount=993.0,
            status=TransactionStatus.ARRIVED,
            expected_date=datetime(2026, 5, 1),
            actual_date=datetime(2026, 5, 1),
            order_count=50,
        )
        assert t.id == "TX001"
        assert t.platform == Platform.AMAZON_US
        assert t.net_amount == 993.0

    def test_pending_no_actual_date(self):
        t = Transaction(
            id="TX002",
            platform=Platform.SHOPEE_MY,
            store_name="Test",
            currency="MYR",
            amount=500.0,
            fee=5.0,
            net_amount=495.0,
            status=TransactionStatus.PENDING,
            expected_date=datetime(2026, 5, 8),
        )
        assert t.actual_date is None
        assert t.status == TransactionStatus.PENDING


class TestExchangeRate:
    def test_creation(self):
        r = ExchangeRate(
            currency_pair="USD/CNY",
            rate=7.2400,
            timestamp=datetime.now(),
            trend=RateTrend.UP,
            change_7d=0.015,
        )
        assert r.currency_pair == "USD/CNY"
        assert r.rate == 7.24
        assert r.trend == RateTrend.UP


class TestExchangeRecord:
    def test_creation(self):
        r = ExchangeRecord(
            id="EX001",
            from_currency="USD",
            to_currency="CNY",
            amount=1000.0,
            rate=7.25,
            cny_amount=7250.0,
            timestamp=datetime.now(),
        )
        assert r.cny_amount == 7250.0
