import json
from datetime import datetime
from tools.base import BaseTool
from data import get_provider
from data.models import TransactionStatus
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import ALERT_ALL_CLEAR


class AlertTool(BaseTool):
    name = "check_alerts"
    description = TOOL_DESCRIPTIONS["check_alerts"]["description"]
    parameters = TOOL_DESCRIPTIONS["check_alerts"]["parameters"]

    def execute(self, days: int = 7) -> str:
        provider = get_provider()
        transactions = provider.get_transactions(days=days)
        alerts = []

        abnormal = [t for t in transactions if t.status == TransactionStatus.ABNORMAL]
        if abnormal:
            for t in abnormal:
                alerts.append({
                    "type": "abnormal_transaction",
                    "severity": "high",
                    "message": f"{t.platform.value} 交易 {t.id} 状态异常，金额 {t.currency} {t.amount}",
                    "transaction_id": t.id,
                    "platform": t.platform.value,
                })

        pending = [t for t in transactions if t.status == TransactionStatus.PENDING]
        now = datetime.now()
        for t in pending:
            overdue_days = (now - t.expected_date).days
            if overdue_days > 3:
                alerts.append({
                    "type": "overdue_payment",
                    "severity": "medium",
                    "message": f"{t.platform.value} 交易 {t.id} 超期 {overdue_days} 天未到账，金额 {t.currency} {t.amount}",
                    "transaction_id": t.id,
                    "overdue_days": overdue_days,
                })

        arrived = [t for t in transactions if t.status == TransactionStatus.ARRIVED]
        by_platform = {}
        for t in arrived:
            by_platform.setdefault(t.platform.value, []).append(t)

        for platform, txs in by_platform.items():
            if len(txs) >= 3:
                amounts = [t.amount for t in txs]
                avg = sum(amounts) / len(amounts)
                for t in txs:
                    if t.amount < avg * 0.3:
                        alerts.append({
                            "type": "amount_deviation",
                            "severity": "low",
                            "message": f"{platform} 交易 {t.id} 金额 {t.currency} {t.amount} 显著低于均值 {round(avg, 2)}",
                            "transaction_id": t.id,
                        })

        result = {
            "scan_period_days": days,
            "total_alerts": len(alerts),
            "alerts": alerts,
            "scanned_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }

        if not alerts:
            result["message"] = ALERT_ALL_CLEAR

        return json.dumps(result, ensure_ascii=False)
