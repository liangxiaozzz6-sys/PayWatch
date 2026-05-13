"""付款交易 & 锁汇接口"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Request

router = APIRouter(tags=["Payouts"])

MOCK_PAYOUT = {
    "id": "PO_001",
    "request_id": "REQ_PO_001",
    "payee_id": "BEN_001",
    "payee_merchant_client_id": "MC_BEN_001",
    "account_id": "ACC_20240101_001",
    "payee_info": {
        "nickname": "US Bank Beneficiary",
        "cert_type": "",
        "cert_no": "",
        "phone_number": "+12125559999",
        "phone_district": "US",
        "address": {
            "country_code": "US",
            "city": "New York",
            "state": "NY",
            "line1": "100 Wall Street",
            "line2": "",
            "postcode": "10005",
        },
        "bank_account_detail": {
            "bank_country_code": "US",
            "account_holder_name": "John Smith",
            "account_holder_type": "INDIVIDUAL",
            "account_currency": "USD",
            "account_number": "9876543210",
            "bank_name": "Bank of America",
            "bank_address": "New York, US",
            "clearing_system": "SWIFT",
            "swift_code": "BOFAUS3N",
            "iban": "",
            "bank_code": "",
            "routing_number": "026009593",
            "sort_code": "",
            "transit_number": "",
            "institution_number": "",
        },
        "additional_info": {},
        "file_ids": [],
    },
    "conversion": {
        "sell_currency": "USD",
        "sell_amount": "5000.00",
        "rate_id": "RATE_001",
        "rate": "7.2400",
        "base_currency": "USD",
        "buy_currency": "CNY",
        "buy_amount": "36200.00",
    },
    "source_currency": "USD",
    "source_amount": "5000.00",
    "target_currency": "USD",
    "target_amount": "5000.00",
    "fee": {"currency": "USD", "amount": "25.00"},
    "purpose": "Trade payment",
    "refund_currency": "",
    "refund_amount": "",
    "failure_code": "",
    "failure_reason": "",
    "status": "SUCCESS",
    "file_ids": [],
    "reference": "INV-2024-001",
    "material": {"merchant_client_id": "", "transaction_document_list": []},
    "additional_info": {"phone": "", "remark": "Monthly supplier payment", "business_order_id": ""},
    "completed_time": "2024-03-15T14:30:00Z",
    "refunded_time": None,
    "create_time": "2024-03-15T10:00:00Z",
}


@router.get("/llg-payouts/{request_id}")
def get_payout(request_id: str):
    return {**MOCK_PAYOUT, "request_id": request_id}


@router.post("/llg-payouts")
async def create_payout(request: Request):
    body = await request.json()
    now = datetime.now().isoformat() + "Z"
    return {
        **MOCK_PAYOUT,
        "id": f"PO_{uuid.uuid4().hex[:8].upper()}",
        "request_id": body.get("request_id", str(uuid.uuid4())),
        "payee_id": body.get("payee_id", ""),
        "payee_merchant_client_id": body.get("payee_merchant_client_id", ""),
        "account_id": body.get("account_id", ""),
        "source_currency": body.get("source_currency", "USD"),
        "source_amount": body.get("source_amount", "0"),
        "target_currency": body.get("target_currency", "USD"),
        "target_amount": body.get("target_amount", "0"),
        "reference": body.get("reference", ""),
        "status": "PROCESSING",
        "completed_time": None,
        "create_time": now,
    }


@router.post("/llg-conversions/lockfx")
async def lock_fx_rate(request: Request):
    body = await request.json()
    sell = body.get("sell_currency", "USD")
    buy = body.get("buy_currency", "CNY")
    rate = "7.2400" if sell == "USD" and buy == "CNY" else "1.0850"
    now = datetime.now().isoformat() + "Z"
    return {
        "rate_id": f"RATE_{uuid.uuid4().hex[:8].upper()}",
        "rate": rate,
        "base_currency": sell,
        "sell_currency": sell,
        "buy_currency": buy,
        "validity": body.get("validity", "T_0"),
        "valid_strarting_after": now,
        "valid_ending_before": now,
    }
