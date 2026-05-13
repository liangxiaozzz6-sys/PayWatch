"""支付 & 退款接口 (llg-request-payments / llg-receipt)"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Request

router = APIRouter(tags=["Payments"])


@router.get("/llg-request-payments/{request_id}")
def get_payment(request_id: str):
    return {
        "id": f"PAY_{uuid.uuid4().hex[:8].upper()}",
        "request_id": request_id,
        "account_id": "ACC_20240101_001",
        "payer_id": "PAYER_001",
        "payer_account_id": "PA_001",
        "payer_name": "Amazon US Marketplace",
        "amount": "1250.00",
        "currency": "USD",
        "purpose": "Platform settlement",
        "reference": "REF-2024-001",
        "expire_time": None,
        "additional_info": {"phone": "", "remark": "", "business_order_id": ""},
        "return_url": "https://merchant.example.com/callback",
        "request_payment_url": f"https://mock.lianlian.com/pay/{request_id}",
        "status": "PAID",
    }


@router.post("/llg-request-payments/url")
async def create_payment_url(request: Request):
    body = await request.json()
    req_id = body.get("request_id", str(uuid.uuid4()))
    return {
        "id": f"PAY_{uuid.uuid4().hex[:8].upper()}",
        "request_id": req_id,
        "account_id": "ACC_20240101_001",
        "payer_id": "",
        "payer_account_id": "",
        "payer_name": "",
        "amount": body.get("amount", "0"),
        "currency": body.get("currency", "USD"),
        "purpose": body.get("purpose", ""),
        "reference": body.get("reference", ""),
        "expire_time": None,
        "additional_info": body.get("additionalInfo", {}),
        "return_url": body.get("return_url", ""),
        "request_payment_url": f"https://mock.lianlian.com/pay/{req_id}",
        "status": "UNPAID",
    }


@router.post("/llg-request-payments/cancel")
async def cancel_payment(request: Request):
    return {"result": True}


@router.post("/llg-receipt/refund")
async def create_refund(request: Request):
    body = await request.json()
    now = datetime.now().isoformat() + "Z"
    return {
        "id": f"RF_{uuid.uuid4().hex[:8].upper()}",
        "request_id": body.get("request_id", str(uuid.uuid4())),
        "request_payment_id": body.get("request_payment_id", ""),
        "pay_currency": body.get("send_currency", "USD"),
        "pay_amount": body.get("send_amount", "0"),
        "send_currency": body.get("send_currency", "USD"),
        "send_amount": body.get("send_amount", "0"),
        "fee": {"currency": "USD", "amount": "0.00"},
        "failure_code": "",
        "failure_reason": "",
        "status": "PROCESSING",
        "reference": body.get("reference", ""),
        "additional_info": body.get("additional_info", {}),
        "create_time": now,
    }


@router.get("/llg-receipt/refund/{request_id}")
def get_refund(request_id: str):
    return {
        "id": f"RF_{uuid.uuid4().hex[:8].upper()}",
        "request_id": request_id,
        "request_payment_id": "PAY_001",
        "pay_currency": "USD",
        "pay_amount": "100.00",
        "send_currency": "USD",
        "send_amount": "100.00",
        "fee": {"currency": "USD", "amount": "0.00"},
        "failure_code": "",
        "failure_reason": "",
        "status": "SUCCESS",
        "reference": "REFUND-001",
        "additional_info": {},
        "create_time": "2024-03-20T10:00:00Z",
    }
