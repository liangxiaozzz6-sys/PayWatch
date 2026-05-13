"""收款人管理接口"""
import uuid
from fastapi import APIRouter, Request

router = APIRouter(tags=["Beneficiary"])

MOCK_BENEFICIARY = {
    "id": "BEN_001",
    "beneficiary_type": "BANK_ACCOUNT",
    "status": "ACCEPTED",
    "merchant_client_id": "MC_BEN_001",
    "email": "beneficiary@example.com",
    "nickname": "US Bank Beneficiary",
    "first_name": "John",
    "middle_name": "",
    "last_name": "Smith",
    "payer_merchant_client_id": "",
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
        "swift_code": "BOFAUS3N",
        "iban": "",
        "routing_number": "026009593",
        "sort_code": "",
        "transit_number": "",
        "institution_number": "",
        "bank_code": "",
        "branch_code": "",
        "clearing_system": "SWIFT",
    },
    "file_ids": [],
    "entity_type": "INDIVIDUAL",
    "base_info": {
        "country_code": "US",
        "corporate_name": "",
        "email": "beneficiary@example.com",
        "first_name": "John",
        "middle_name": "",
        "last_name": "Smith",
        "nickname": "US Bank Beneficiary",
    },
    "user_kyc_name": "John Smith",
    "user_kyc_status": "ACCEPTED",
    "additional_info": {"phone": "", "remark": "", "business_order_id": ""},
    "failure_code": "",
    "failure_reason": "",
}


@router.post("/llg-beneficiary/connect")
async def connect_beneficiary(request: Request):
    body = await request.json()
    return {
        "id": f"BEN_{uuid.uuid4().hex[:8].upper()}",
        "agreement_no": f"AGREE_{uuid.uuid4().hex[:10].upper()}",
        "merchant_client_id": body.get("merchant_client_id", ""),
        "merchant_client_name": body.get("merchant_client_name", ""),
        "signing_url": f"https://mock.lianlian.com/sign/{uuid.uuid4().hex[:12]}",
        "signing_complete": True,
        "additional_info": body.get("additional_info", {}),
    }


@router.post("/llg-beneficiary")
async def create_beneficiary(request: Request):
    body = await request.json()
    return {
        **MOCK_BENEFICIARY,
        "id": f"BEN_{uuid.uuid4().hex[:8].upper()}",
        "beneficiary_type": body.get("beneficiary_type", "BANK_ACCOUNT"),
        "merchant_client_id": body.get("merchant_client_id", ""),
        "entity_type": body.get("entity_type", "CORPORATE"),
        "status": "UNDER_REVIEW",
    }


@router.get("/llg-beneficiary/{beneficiary_id}")
def get_beneficiary(beneficiary_id: str):
    return {**MOCK_BENEFICIARY, "id": beneficiary_id}


@router.delete("/llg-beneficiary/{beneficiary_id}")
def delete_beneficiary(beneficiary_id: str):
    return None


@router.post("/llg-beneficiary/list")
async def list_beneficiaries(request: Request):
    return {"page_list": [MOCK_BENEFICIARY], "total_count": 1}


@router.get("/llg-beneficiary/merchant-client-id/{merchant_client_id}")
def get_beneficiary_by_merchant_id(merchant_client_id: str):
    return {**MOCK_BENEFICIARY, "merchant_client_id": merchant_client_id}


@router.delete("/llg-beneficiary/merchant-client-id/{merchant_client_id}")
def delete_beneficiary_by_merchant_id(merchant_client_id: str):
    return None
