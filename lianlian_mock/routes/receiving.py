"""收款账户（VBA）及收款确认接口"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Request

router = APIRouter(tags=["Receiving"])

MOCK_VBA = {
    "id": "VBA_001",
    "nickname": "USD Receiving Account",
    "bank_info": {
        "account_type": "Checking",
        "account_holders_name": "ShawnTech Global Ltd",
        "bank_account_number": "8888000012345678",
        "bank_name": "JPMorgan Chase",
        "bank_country_region": "US",
        "bank_address": "383 Madison Avenue, New York, NY",
        "bank_id": "BANK_US_001",
        "routing_info": {
            "routing_type": "SWIFT",
            "routing_value": "CHASUS33",
        },
        "create_time": "2024-01-15T10:00:00Z",
    },
    "additional_info": {
        "phone": "13800138000",
        "remark": "Primary USD account",
        "business_order_id": "BIZ_001",
    },
    "status": "ACTIVE",
    "create_time": "2024-01-15T10:00:00Z",
}


@router.post("/llg-receiving/accounts")
async def create_receiving_account(request: Request):
    body = await request.json()
    return {
        "id": f"VBA_{uuid.uuid4().hex[:8].upper()}",
        "nickname": body.get("nick_name", "New VBA"),
        "bank_info": {
            "account_type": "Checking",
            "account_holders_name": "ShawnTech Global Ltd",
            "bank_account_number": f"88880000{uuid.uuid4().int % 100000000:08d}",
            "bank_name": "JPMorgan Chase",
            "bank_country_region": body.get("country_code", "US"),
            "bank_address": "383 Madison Avenue, New York, NY",
            "bank_id": f"BANK_{uuid.uuid4().hex[:6].upper()}",
            "routing_info": {"routing_type": "SWIFT", "routing_value": "CHASUS33"},
            "create_time": datetime.now().isoformat() + "Z",
        },
        "additional_info": body.get("additional_info", {}),
        "status": "APPLYING",
        "create_time": datetime.now().isoformat() + "Z",
    }


@router.get("/llg-receiving/accounts")
def list_receiving_accounts():
    return [MOCK_VBA]


@router.get("/llg-receiving/accounts/{account_id}")
def get_receiving_account(account_id: str):
    return {**MOCK_VBA, "id": account_id}


@router.post("/llg-receivings/deposit")
async def confirm_deposit(request: Request):
    body = await request.json()
    return {
        "action_type": body.get("action_type", "PROCESS"),
        "action_time": datetime.now().isoformat() + "Z",
        "id": body.get("id", "DEP_001"),
        "status": "PROCESSING",
    }
