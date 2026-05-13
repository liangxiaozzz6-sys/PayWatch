"""提现接口"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Request

router = APIRouter(tags=["Withdraw"])

MOCK_WITHDRAW = {
    "request_id": "REQ_WD_001",
    "business_order_id": "BIZ_WD_001",
    "beneficiary_id": "BEN_001",
    "conversion": {
        "sell_currency": "USD",
        "sell_amount": "10000.00",
        "rate_id": "RATE_WD_001",
        "rate": "7.2350",
        "base_currency": "USD",
        "buy_currency": "CNY",
        "buy_amount": "72350.00",
        "expire_time": None,
        "create_time": "2024-03-20T09:00:00Z",
    },
    "withdraw_currency": "USD",
    "withdraw_amount": "10000.00",
    "send_currency": "CNY",
    "send_amount": "72350.00",
    "fee": {"currency": "USD", "amount": "30.00"},
    "refund_currency": "",
    "refund_amount": "",
    "failure_code": "",
    "failure_reason": "",
    "status": "SUCCESS",
    "reference": "WD-2024-001",
    "additional_info": {"phone": "", "remark": "Monthly withdrawal", "business_order_id": "BIZ_WD_001"},
    "create_time": "2024-03-20T09:00:00Z",
}


@router.post("/llg-withdraw")
async def create_withdraw(request: Request):
    body = await request.json()
    now = datetime.now().isoformat() + "Z"
    return {
        **MOCK_WITHDRAW,
        "request_id": body.get("request_id", str(uuid.uuid4())),
        "business_order_id": body.get("business_order_id", ""),
        "beneficiary_id": body.get("beneficiary_id", ""),
        "withdraw_currency": body.get("withdraw_currency", "USD"),
        "withdraw_amount": body.get("withdraw_amount", "0"),
        "reference": body.get("reference", ""),
        "status": "PROCESSING",
        "create_time": now,
    }


@router.get("/llg-withdraw/{request_id}")
def get_withdraw(request_id: str):
    return {**MOCK_WITHDRAW, "request_id": request_id}
