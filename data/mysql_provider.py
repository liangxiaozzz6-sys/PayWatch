from datetime import datetime, timedelta
from data.provider import DataProvider
from data.models import Transaction, WalletBalance, ExchangeRate, Platform, TransactionStatus, RateTrend
from data.database import get_cursor


_PLATFORM_MAP = {v.value: v for v in Platform}
_STATUS_MAP = {v.value: v for v in TransactionStatus}
_TREND_MAP = {v.value: v for v in RateTrend}


class MySQLProvider(DataProvider):
    """基于 MySQL 数据库的实现"""

    def get_transactions(
        self, days: int = 7, platform: str | None = None, status: str | None = None
    ) -> list[Transaction]:
        cutoff = datetime.now() - timedelta(days=days)
        sql = "SELECT * FROM transactions WHERE expected_date >= %s"
        params: list = [cutoff]

        if platform:
            sql += " AND platform = %s"
            params.append(platform)
        if status:
            sql += " AND status = %s"
            params.append(status)

        sql += " ORDER BY expected_date DESC"

        with get_cursor() as cursor:
            cursor.execute(sql, params)
            rows = cursor.fetchall()

        return [self._row_to_transaction(r) for r in rows]

    def get_balances(self, currency: str | None = None) -> list[WalletBalance]:
        if currency:
            sql = "SELECT * FROM wallet_balances WHERE currency = %s"
            params = [currency.upper()]
        else:
            sql = "SELECT * FROM wallet_balances"
            params = []

        with get_cursor() as cursor:
            cursor.execute(sql, params)
            rows = cursor.fetchall()

        return [
            WalletBalance(
                currency=r["currency"],
                available=float(r["available"]),
                frozen=float(r["frozen"]),
                pending=float(r["pending"]),
            )
            for r in rows
        ]

    def get_exchange_rates(self, pair: str | None = None) -> list[ExchangeRate]:
        if pair:
            sql = """SELECT * FROM exchange_rates
                     WHERE currency_pair = %s
                     ORDER BY recorded_at DESC LIMIT 1"""
            params = [pair.upper()]
        else:
            sql = """SELECT e1.* FROM exchange_rates e1
                     INNER JOIN (
                         SELECT currency_pair, MAX(recorded_at) as max_time
                         FROM exchange_rates GROUP BY currency_pair
                     ) e2 ON e1.currency_pair = e2.currency_pair AND e1.recorded_at = e2.max_time"""
            params = []

        with get_cursor() as cursor:
            cursor.execute(sql, params)
            rows = cursor.fetchall()

        return [
            ExchangeRate(
                currency_pair=r["currency_pair"],
                rate=float(r["rate"]),
                timestamp=r["recorded_at"],
                trend=_TREND_MAP.get(r["trend"], RateTrend.STABLE),
            )
            for r in rows
        ]

    def get_today_transactions(self) -> list[Transaction]:
        today = datetime.now().date()
        sql = """SELECT * FROM transactions
                 WHERE DATE(actual_date) = %s OR DATE(expected_date) = %s"""

        with get_cursor() as cursor:
            cursor.execute(sql, [today, today])
            rows = cursor.fetchall()

        return [self._row_to_transaction(r) for r in rows]

    def _row_to_transaction(self, r: dict) -> Transaction:
        return Transaction(
            id=r["id"],
            platform=_PLATFORM_MAP.get(r["platform"], Platform.AMAZON_US),
            store_name=r["store_name"],
            currency=r["currency"],
            amount=float(r["amount"]),
            fee=float(r["fee"]),
            net_amount=float(r["net_amount"]),
            status=_STATUS_MAP.get(r["status"], TransactionStatus.PENDING),
            expected_date=r["expected_date"],
            actual_date=r["actual_date"],
            order_count=r["order_count"],
        )
