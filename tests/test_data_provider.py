"""数据层 MockProvider 测试"""
from data.mock_provider import MockProvider
from data.models import Platform, TransactionStatus


class TestMockProviderTransactions:
    def setup_method(self):
        self.provider = MockProvider()

    def test_get_transactions_default(self):
        txs = self.provider.get_transactions()
        assert len(txs) > 0
        for t in txs:
            assert t.amount > 0
            assert t.fee >= 0
            assert t.net_amount > 0

    def test_get_transactions_by_days(self):
        txs_7 = self.provider.get_transactions(days=7)
        txs_30 = self.provider.get_transactions(days=30)
        assert len(txs_30) >= len(txs_7)

    def test_get_transactions_by_platform(self):
        txs = self.provider.get_transactions(days=30, platform="Amazon US")
        for t in txs:
            assert t.platform == Platform.AMAZON_US

    def test_get_transactions_by_status(self):
        txs = self.provider.get_transactions(days=30, status="arrived")
        for t in txs:
            assert t.status == TransactionStatus.ARRIVED

    def test_get_transactions_combined_filter(self):
        txs = self.provider.get_transactions(days=30, platform="Amazon US", status="arrived")
        for t in txs:
            assert t.platform == Platform.AMAZON_US
            assert t.status == TransactionStatus.ARRIVED

    def test_get_transactions_nonexistent_platform(self):
        txs = self.provider.get_transactions(days=30, platform="NonExistent")
        assert txs == []

    def test_get_transactions_zero_days(self):
        txs = self.provider.get_transactions(days=0)
        assert isinstance(txs, list)


class TestMockProviderBalances:
    def setup_method(self):
        self.provider = MockProvider()

    def test_get_all_balances(self):
        balances = self.provider.get_balances()
        assert len(balances) == 3
        currencies = {b.currency for b in balances}
        assert currencies == {"USD", "EUR", "MYR"}

    def test_get_balance_by_currency(self):
        balances = self.provider.get_balances("USD")
        assert len(balances) == 1
        assert balances[0].currency == "USD"
        assert balances[0].available == 12580.50

    def test_get_balance_case_insensitive(self):
        balances = self.provider.get_balances("usd")
        assert len(balances) == 1
        assert balances[0].currency == "USD"

    def test_get_balance_nonexistent(self):
        balances = self.provider.get_balances("JPY")
        assert balances == []


class TestMockProviderExchangeRates:
    def setup_method(self):
        self.provider = MockProvider()

    def test_get_all_rates(self):
        rates = self.provider.get_exchange_rates()
        assert len(rates) == 3
        pairs = {r.currency_pair for r in rates}
        assert "USD/CNY" in pairs
        assert "EUR/CNY" in pairs
        assert "MYR/CNY" in pairs

    def test_get_rate_by_pair(self):
        rates = self.provider.get_exchange_rates("USD/CNY")
        assert len(rates) == 1
        assert rates[0].currency_pair == "USD/CNY"
        assert rates[0].rate > 0

    def test_get_rate_nonexistent_pair(self):
        rates = self.provider.get_exchange_rates("GBP/CNY")
        assert rates == []


class TestMockProviderTodayTransactions:
    def setup_method(self):
        self.provider = MockProvider()

    def test_get_today_transactions(self):
        txs = self.provider.get_today_transactions()
        assert isinstance(txs, list)
