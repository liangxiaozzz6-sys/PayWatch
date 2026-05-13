"""银行账户收款人 & 连连账户收款人接口"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Request

router = APIRouter(tags=["Contacts"])

MOCK_BANK_CONTACT = {
    "id": "BC_001",
    "entity_type": "CORPORATE",
    "country_code": "US",
    "email": "payee@example.com",
    "name": "US Supplier Inc",
    "merchant_client_id": "MC_001",
    "payer_merchant_client_id": "",
    "cert_type": "",
    "cert_no": "",
    "phone_number": "+12125551234",
    "phone_district": "US",
    "address": {
        "country_code": "US",
        "city": "New York",
        "state": "NY",
        "line1": "350 Fifth Avenue",
        "line2": "Suite 3300",
        "postcode": "10118",
    },
    "bank_account_detail": {
        "bank_country_code": "US",
        "account_holder_name": "US Supplier Inc",
        "account_holder_type": "CORPORATE",
        "account_currency": "USD",
        "account_number": "021000021123456789",
        "clearing_system": "SWIFT",
        "swift_code": "CITIUS33",
        "iban": "",
        "bank_code": "",
        "branch_code": "",
        "routing_number": "021000021",
        "sort_code": "",
        "transit_number": "",
        "institution_number": "",
    },
    "status": "ACCEPTED",
    "additional_info": {"phone": "", "remark": "Primary supplier", "business_order_id": ""},
    "file_ids": [],
}

MOCK_NETWORK_CONTACT = {
    "id": "NC_001",
    "merchant_client_id": "MC_NET_001",
    "entity_type": "CORPORATE",
    "base_info": {
        "country_code": "CN",
        "corporate_name": "LianLian Partner Corp",
        "email": "partner@lianlian.com",
        "first_name": "",
        "middle_name": "",
        "last_name": "",
        "nickname": "LL Partner",
    },
    "status": "ACCEPTED",
    "additional_info": {"phone": "", "remark": "", "business_order_id": ""},
    "user_kyc_name": "LianLian Partner Corp",
    "user_kyc_status": "ACCEPTED",
}


@router.get("/llg-contacts/bank/list")
async def list_bank_contacts(request: Request):
    return {"page_list": [MOCK_BANK_CONTACT], "total_count": 1}


@router.get("/llg-contacts/bank/{contact_id}")
def get_bank_contact(contact_id: str):
    return {
        "address": MOCK_BANK_CONTACT["address"],
        "entity_type": "CORPORATE",
        "type": "BANK_ACCOUNT",
        "bank_info": {
            "account_number": MOCK_BANK_CONTACT["bank_account_detail"]["account_number"],
            "account_currency": "USD",
            "bank_country_code": "US",
            "swift_code": "CITIUS33",
            "iban": "",
            "bank_address": "US",
            "holder_type": "CORPORATE",
            "holder_name": "US Supplier Inc",
        },
        "user_id": "2022042512674869",
        "base_info": {
            "country_code": "US",
            "corporate_name": "US Supplier Inc",
            "email": "payee@example.com",
        },
        "id": contact_id,
        "status": "ACCEPTED",
    }


@router.delete("/llg-contacts/bank/{contact_id}")
def delete_bank_contact(contact_id: str):
    return None


@router.post("/llg-contacts/bank")
async def create_bank_contact(request: Request):
    body = await request.json()
    return {
        **MOCK_BANK_CONTACT,
        "id": f"BC_{uuid.uuid4().hex[:8].upper()}",
        "email": body.get("email", ""),
        "name": body.get("nickname", ""),
        "merchant_client_id": body.get("merchant_client_id", ""),
        "address": body.get("address", MOCK_BANK_CONTACT["address"]),
        "bank_account_detail": body.get("bank_account_detail", MOCK_BANK_CONTACT["bank_account_detail"]),
        "status": "UNDER_REVIEW",
    }


@router.get("/llg-contacts/bank/merchant-client-id/{merchant_client_id}")
def get_bank_contact_by_merchant_id(merchant_client_id: str):
    return {**MOCK_BANK_CONTACT, "merchant_client_id": merchant_client_id}


@router.delete("/llg-contacts/bank/merchant-client-id/{merchant_client_id}")
def delete_bank_contact_by_merchant_id(merchant_client_id: str):
    return None


@router.post("/llg-agreements/signing")
async def sign_agreement(request: Request):
    body = await request.json()
    return {
        "id": f"AGR_{uuid.uuid4().hex[:8].upper()}",
        "merchant_client_id": body.get("merchant_client_id", ""),
        "merchant_client_name": body.get("merchant_client_name", ""),
        "signing_url": f"https://mock.lianlian.com/sign/{uuid.uuid4().hex[:12]}",
        "context_info": body.get("additional_info", {}),
        "signing_complete": True,
        "agreement_no": f"AGREE_{uuid.uuid4().hex[:10].upper()}",
    }


@router.get("/llg-contacts/network/list")
async def list_network_contacts(request: Request):
    return {"page_list": [MOCK_NETWORK_CONTACT], "total_count": 1}


@router.get("/llg-contacts/network/{contact_id}")
def get_network_contact(contact_id: str):
    return {**MOCK_NETWORK_CONTACT, "id": contact_id}


@router.delete("/llg-contacts/network/{contact_id}")
def delete_network_contact(contact_id: str):
    return None


@router.get("/llg-contacts/network/merchant-client-id/{merchant_client_id}")
def get_network_contact_by_merchant_id(merchant_client_id: str):
    return {**MOCK_NETWORK_CONTACT, "merchant_client_id": merchant_client_id}


@router.delete("/llg-contacts/network/merchant-client-id/{merchant_client_id}")
def delete_network_contact_by_merchant_id(merchant_client_id: str):
    return None
