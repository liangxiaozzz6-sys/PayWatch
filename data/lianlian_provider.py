"""通过连连 API 实现 DataProvider 接口"""
from datetime import datetime, timedelta

from data.provider import DataProvider
from data.models import Transaction, WalletBalance, ExchangeRate, Platform, TransactionStatus, RateTrend
from lianlian.factory import get_lianlian_client
from lianlian.errors import LianLianError


_STATUS_MAP = {
    "SUCCESS": TransactionStatus.ARRIVED,
    "PROCESSING": TransactionStatus.PENDING,
    "PENDING": TransactionStatus.PENDING,
    "FAILED": TransactionStatus.ABNORMAL,
}

_TYPE_TO_PLATFORM = {
    "PAYOUT": Platform.AMAZON_US,
    "RECEIVING": Platform.AMAZON_EU,
    "WITHDRAW": Platform.AMAZON_US,
    "REFUND": Platform.SHOPEE_MY,
}


class LianLianProvider(DataProvider):
    def __init__(self):
        self._client = get_lianlian_client()

    def get_balances(self, currency: str | None = None) -> list[WalletBalance]:
        try:
            data = self._client.get("/llg-balances")
        except LianLianError:
            return []

        results = []
        for item in data:
            if currency and item["currency"] != currency.upper():
                continue
            results.append(WalletBalance(
                currency=item["currency"],
                available=float(item["available_amount"]),
                frozen=float(item.get("reserved_amount", "0")),
                pending=float(item["pending_amount"]),
            ))
        return results

    def get_transactions(
        self, days: int = 7, platform: str | None = None, status: str | None = None
    ) -> list[Transaction]:
        try:
            params = {"page": 0, "page_size": 50}
            if status:
                status_map = {"pending": "PROCESSING", "arrived": "SUCCESS", "abnormal": "FAILED"}
                params["status"] = status_map.get(status, status.upper())
            data = self._client.get("/llg-transactions", params)
        except LianLianError:
            return []

        results = []
        cutoff = datetime.now() - timedelta(days=days)

        for item in data.get("data", []):
            create_ts = item.get("create_time", 0)
            create_dt = datetime.fromtimestamp(create_ts) if create_ts else datetime.now()
            if create_dt < cutoff:
                continue

            txn_type = item.get("type", "PAYOUT")
            plat = _TYPE_TO_PLATFORM.get(txn_type, Platform.AMAZON_US)
            if platform and plat.value.lower() != platform.lower():
                continue

            amount = float(item.get("amount", "0"))
            fee = round(amount * 0.007, 2)
            txn_status = _STATUS_MAP.get(item.get("status", ""), TransactionStatus.PENDING)

            results.append(Transaction(
                id=item.get("id", ""),
                platform=plat,
                store_name=item.get("name", ""),
                currency=item.get("currency", "USD"),
                amount=amount,
                fee=fee,
                net_amount=round(amount - fee, 2),
                status=txn_status,
                expected_date=create_dt,
                actual_date=create_dt if txn_status == TransactionStatus.ARRIVED else None,
                order_count=0,
            ))
        return results

    def get_exchange_rates(self, pair: str | None = None) -> list[ExchangeRate]:
        pairs = [pair] if pair else ["USD/CNY", "EUR/CNY", "GBP/CNY"]
        results = []
        now = datetime.now()

        for p in pairs:
            parts = p.split("/")
            pay_cur = parts[0] if len(parts) == 2 else "USD"
            send_cur = parts[1] if len(parts) == 2 else "CNY"
            try:
                data = self._client.post("/llg-estimate", {
                    "transaction_type": "WITHDRAW",
                    "pay_currency": pay_cur,
                    "pay_amount": "1000",
                    "send_currency": send_cur,
                })
                rate = float(data["conversion"]["rate"])
            except (LianLianError, KeyError, ValueError):
                rate = 7.24 if pay_cur == "USD" else 7.85
            results.append(ExchangeRate(
                currency_pair=p,
                rate=rate,
                timestamp=now,
                trend=RateTrend.STABLE,
                change_7d=0.0,
            ))
        return results

    def get_today_transactions(self) -> list[Transaction]:
        return self.get_transactions(days=1)
