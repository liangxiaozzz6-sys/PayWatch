"""贸易材料接口"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Request

router = APIRouter(tags=["Documents"])

MOCK_DOCUMENT = {
    "request_id": "REQ_DOC_001",
    "payer_id": "PAYER_001",
    "payer_merchant_client_id": "MC_PAYER_001",
    "payee_id": "BEN_001",
    "payee_merchant_client_id": "MC_BEN_001",
    "contract_no": "CONTRACT_2024_001",
    "business_type": "ECOMMERCE",
    "purpose": "PAYOUT",
    "template": "REGULAR",
    "counterparty_details": {"name": "Amazon US", "country_code": "US"},
    "trade_time": "2024-03-01T00:00:00Z",
    "trade_currency": "USD",
    "trade_amount": "50000.00",
    "currency_type": "USD",
    "source_currency": "USD",
    "target_currency": "CNY",
    "pre_charge_money": "0",
    "business_details": {
        "website": "https://amazon.com/shop/shawntech",
        "product_info": [
            {
                "product_name": "Electronics",
                "quantity": "500",
                "service_detail": "",
                "service_time": "",
                "unit": "PCS",
                "product_id": "PROD_001",
                "product_category": "ELECTRONICS",
            }
        ],
        "logistic_info": {
            "delivered": "TRUE",
            "buyer_flag": "NEW_BUYER",
            "destination": "US",
            "delivery_date": "2024-03-10T00:00:00Z",
            "estimated_delivery_date": None,
            "delivery_mode": "CFR",
            "shipping_type": "MARINE_TRANSPORT",
            "logistics_company": "FedEx",
            "logistics_order_no": "FX123456789",
        },
        "attachments": [],
    },
    "transaction_document_id": "TDOC_001",
    "create_time": "2024-03-01T08:00:00Z",
    "update_time": "2024-03-01T08:00:00Z",
    "status": "ACCEPTED",
    "failure_code": "",
    "failure_reason": "",
    "total_quota": "50000.00",
    "available_quota": "35000.00",
    "used_quota": "15000.00",
    "available_quota_receive": "20000.00",
    "used_quota_receive": "5000.00",
    "available_quota_payout": "15000.00",
    "used_quota_payout": "10000.00",
}


@router.post("/llg-document/transaction/document")
async def create_document(request: Request):
    body = await request.json()
    now = datetime.now().isoformat() + "Z"
    return {
        "request_id": body.get("request_id", str(uuid.uuid4())),
        "merchant_client_id": "MC_001",
        "contract_no": f"CONTRACT_{uuid.uuid4().hex[:8].upper()}",
        "business_type": body.get("business_type", "ECOMMERCE"),
        "original_order_type": "GOODS",
        "purpose": body.get("purpose", "PAYOUT"),
        "owner_type": "BENEFICIARY",
        "owner_id": body.get("payee_id", ""),
        "template": "REGULAR",
        "transaction_document_id": f"TDOC_{uuid.uuid4().hex[:8].upper()}",
        "counterparty_details": body.get("counterparty_details", {}),
        "trade_time": body.get("trade_time"),
        "trade_currency": body.get("trade_currency", "USD"),
        "trade_amount": body.get("trade_amount", "0"),
        "business_details": body.get("business_details", {}),
        "memo": "",
        "create_time": now,
        "status": "PROCESSING",
        "failure_code": "",
        "failure_reason": "",
    }


@router.get("/llg-document/transaction/document/{doc_id}")
def get_document(doc_id: str):
    return {**MOCK_DOCUMENT, "transaction_document_id": doc_id}


@router.get("/llg-document/transaction/document/list")
async def list_documents(request: Request):
    return {"page_list": [MOCK_DOCUMENT], "total_count": 1}


@router.get("/llg-document/quota")
async def get_document_quota(request: Request):
    return {
        "merchant_client_id": "MC_001",
        "transaction_document_quota_list": [
            {
                "transaction_document_batch_id": "TDOC_001",
                "available_quota": "35000.00",
                "currency": "USD",
            }
        ],
        "amount": "50000.00",
        "currency": "USD",
    }
