"""收单支付 & 退款 & 对账接口 (acquire-*)"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Request

router = APIRouter(tags=["Acceptance"])


@router.post("/acquire-request-payment/url")
async def create_acquire_payment(request: Request):
    body = await request.json()
    req_id = body.get("request_id", str(uuid.uuid4()))
    return {
        "request_id": req_id,
        "business_order_id": body.get("business_order_id", ""),
        "amount": body.get("amount", "0"),
        "currency": body.get("currency", "USD"),
        "payment_method": body.get("payment_method", "Pay with LianLian"),
        "customer": body.get("customer", {}),
        "orders": body.get("orders", []),
        "expiry_time": body.get("expiry_time"),
        "additional_info": body.get("additional_info", {}),
        "return_url": body.get("return_url", ""),
        "payment_request_url": f"https://mock.lianlian.com/acquire/{req_id}",
        "status": "UNPAID",
    }


@router.post("/acquire-request-payment/cancel")
async def cancel_acquire_payment(request: Request):
    return {"result": True}


@router.get("/acquire-request-payment/{request_id}")
def get_acquire_payment(request_id: str):
    return {
        "id": f"ACQ_{uuid.uuid4().hex[:8].upper()}",
        "request_id": request_id,
        "amount": "99.99",
        "currency": "USD",
        "payment_method": "Pay with LianLian",
        "customer": {
            "customer_id": "CUST_001",
            "customer_name": "Test Customer",
            "customer_country": "US",
            "customer_type": "INDIVIDUAL",
        },
        "orders": [],
        "expiry_time": None,
        "additional_info": {},
        "pay_success_time": 1714521600,
        "create_time": 1714435200,
        "payment_status": "SUCCESS",
    }


@router.post("/acquire-payment/refund")
async def create_acquire_refund(request: Request):
    body = await request.json()
    now = datetime.now().isoformat() + "Z"
    return {
        "id": f"ARF_{uuid.uuid4().hex[:8].upper()}",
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


@router.get("/acquire-payment/refund/{request_id}")
def get_acquire_refund(request_id: str):
    return {
        "id": f"ARF_{uuid.uuid4().hex[:8].upper()}",
        "request_id": request_id,
        "request_payment_id": "ACQ_001",
        "pay_currency": "USD",
        "pay_amount": "50.00",
        "send_currency": "USD",
        "send_amount": "50.00",
        "fee": {"currency": "USD", "amount": "0.00"},
        "failure_code": "",
        "failure_reason": "",
        "status": "SUCCESS",
        "reference": "ACQ-REFUND-001",
        "additional_info": {},
        "create_time": "2024-03-25T10:00:00Z",
    }


@router.post("/acquire-settlement-report")
async def get_settlement_report(request: Request):
    return {
        "page_list": [
            {
                "id": "STL_001",
                "file_id": "FILE_STL_001",
                "total_payments": 150,
                "total_refunds": 5,
                "settlement_amount": "14520.50",
                "settlement_currency": "USD",
                "create_time": 1714521600,
                "status": "SUCCESS",
                "completion_time": 1714608000,
            }
        ],
        "total_count": 1,
    }
