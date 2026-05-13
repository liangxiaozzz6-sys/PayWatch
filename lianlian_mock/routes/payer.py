"""付款人管理接口"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Request

router = APIRouter(tags=["Payer"])

MOCK_PAYER = {
    "id": "PAYER_001",
    "merchant_client_id": "MC_PAYER_001",
    "payer_type": "CORPORATE",
    "payer_name": "Amazon US Marketplace",
    "cert_no": "",
    "cert_type": "",
    "country_code": "US",
    "phone_number": "+12065551234",
    "phone_district": "US",
    "status": "ACCEPTED",
    "failure_reason": "",
    "additional_info": {"phone": "", "remark": "Amazon platform", "business_order_id": ""},
    "create_time": "2024-01-10T08:00:00Z",
    "update_time": "2024-01-10T08:00:00Z",
}


@router.post("/llg-contacts/payer")
async def create_payer(request: Request):
    body = await request.json()
    return {
        **MOCK_PAYER,
        "id": f"PAYER_{uuid.uuid4().hex[:8].upper()}",
        "merchant_client_id": body.get("merchant_client_id", ""),
        "payer_type": body.get("payer_type", "INDIVIDUAL"),
        "payer_name": body.get("payer_name", ""),
        "country_code": body.get("country_code", "US"),
        "status": "UNDER_REVIEW",
        "create_time": datetime.now().isoformat() + "Z",
        "update_time": datetime.now().isoformat() + "Z",
    }


@router.get("/llg-contacts/payer/list")
async def list_payers(request: Request):
    return {"page_list": [MOCK_PAYER], "total_count": 1}


@router.get("/llg-contacts/payer/merchant-client-id/{merchant_client_id}")
def get_payer_by_merchant_id(merchant_client_id: str):
    return {
        "id": MOCK_PAYER["id"],
        "merchant_client_id": merchant_client_id,
        "payer_type": "CORPORATE",
        "payer_name": "Amazon US Marketplace",
        "cert_type": "",
        "cert_no": "",
        "country_code": "US",
        "phone_number": "+12065551234",
        "phone_district": "US",
        "status": "ACCEPTED",
        "address": {
            "city": "Seattle",
            "state": "WA",
            "postcode": "98109",
            "line1": "410 Terry Ave N",
            "line2": "",
        },
    }


@router.get("/llg-contacts/payer/{payer_id}")
def get_payer(payer_id: str):
    return {
        "id": payer_id,
        "merchant_client_id": MOCK_PAYER["merchant_client_id"],
        "payer_type": "CORPORATE",
        "payer_name": "Amazon US Marketplace",
        "cert_type": "",
        "cert_no": "",
        "country_code": "US",
        "phone_number": "+12065551234",
        "phone_district": "US",
        "file_ids": [],
        "status": "ACCEPTED",
        "address": {
            "city": "Seattle",
            "state": "WA",
            "postcode": "98109",
            "line1": "410 Terry Ave N",
            "line2": "",
        },
    }


@router.delete("/llg-contacts/payer/{payer_id}")
def delete_payer(payer_id: str):
    return None


@router.delete("/llg-contacts/payer/merchant-client-id/{merchant_client_id}")
def delete_payer_by_merchant_id(merchant_client_id: str):
    return None
