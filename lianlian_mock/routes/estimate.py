"""试算接口"""
from datetime import datetime
from fastapi import APIRouter, Request

router = APIRouter(tags=["Estimate"])


@router.post("/llg-estimate")
async def estimate(request: Request):
    body = await request.json()
    pay_currency = body.get("pay_currency", "USD")
    send_currency = body.get("send_currency", "CNY")
    pay_amount = body.get("pay_amount", "1000.00")
    send_amount = body.get("send_amount", "")

    if pay_currency == "USD" and send_currency == "CNY":
        rate = "7.2400"
    elif pay_currency == "EUR" and send_currency == "CNY":
        rate = "7.8500"
    elif pay_currency == "GBP" and send_currency == "CNY":
        rate = "9.1200"
    else:
        rate = "1.0000"

    if pay_amount and not send_amount:
        computed_send = f"{float(pay_amount) * float(rate):.2f}"
    elif send_amount and not pay_amount:
        computed_send = send_amount
        pay_amount = f"{float(send_amount) / float(rate):.2f}"
    else:
        computed_send = f"{float(pay_amount) * float(rate):.2f}"

    now = datetime.now().isoformat() + "Z"
    return {
        "transaction_type": body.get("transaction_type", "WITHDRAW"),
        "pay_currency": pay_currency,
        "pay_amount": pay_amount,
        "send_currency": send_currency,
        "send_amount": computed_send,
        "rate_id": body.get("rate_id", ""),
        "account_id": body.get("account_id", ""),
        "beneficiary": body.get("beneficiary", {}),
        "conversion": {
            "sell_currency": pay_currency,
            "sell_amount": pay_amount,
            "rate_id": "RATE_EST_001",
            "rate": rate,
            "base_currency": pay_currency,
            "buy_currency": send_currency,
            "buy_amount": computed_send,
            "create_time": now,
            "expire_time": now,
        },
        "fee": {"currency": pay_currency, "amount": "25.00"},
        "additional_info": body.get("additional_info", {}),
    }
