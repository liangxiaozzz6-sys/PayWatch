"""账户管理接口"""
import uuid
from fastapi import APIRouter, Request

router = APIRouter(tags=["Accounts"])

MOCK_ACCOUNT = {
    "account_id": "ACC_20240101_001",
    "email": "merchant@example.com",
    "name": "ShawnTech Global Ltd",
    "country_code": "CN",
    "entity_type": "CORPORATE",
    "phone_district": "CN",
    "phone": "13800138000",
    "status": "ACTIVE",
    "kyc_status": "ACCEPTED",
    "kyc_comments": [],
}


@router.post("/llg-accounts/account")
async def create_account(request: Request):
    body = await request.json()
    return {
        **MOCK_ACCOUNT,
        "email": body.get("email", MOCK_ACCOUNT["email"]),
        "country_code": body.get("country_code", "CN"),
        "entity_type": body.get("entity_type", "CORPORATE"),
        "status": "INIT",
        "kyc_status": "UNDER_REVIEW",
    }


@router.get("/llg-accounts/account")
def get_account():
    return MOCK_ACCOUNT


@router.post("/llg-accounts/relate/account")
async def create_related_account(request: Request):
    body = await request.json()
    return {
        "account_id": body.get("account_id", MOCK_ACCOUNT["account_id"]),
        "email": "related@example.com",
        "name": "ShawnTech Sub Account",
        "country_code": "CN",
        "entity_type": "CORPORATE",
        "phone_district": "CN",
        "phone": "13800138001",
        "identifier": str(uuid.uuid4()),
        "status": "INIT",
    }


@router.post("/llg-accounts/corporate")
async def submit_corporate_kyc(request: Request):
    body = await request.json()
    return {
        "account_id": MOCK_ACCOUNT["account_id"],
        "apply_id": f"APPLY_{uuid.uuid4().hex[:8].upper()}",
        "email": MOCK_ACCOUNT["email"],
        "name": "ShawnTech Global Ltd",
        "country_code": body.get("region", "CN"),
        "entity_type": "CORPORATE",
        "phone_district": "CN",
        "phone": "13800138000",
        "identifier": str(uuid.uuid4()),
        "status": "INIT",
    }


@router.post("/llg-accounts/individual")
async def submit_individual_kyc(request: Request):
    body = await request.json()
    return {
        "account_id": MOCK_ACCOUNT["account_id"],
        "apply_id": f"APPLY_{uuid.uuid4().hex[:8].upper()}",
        "email": MOCK_ACCOUNT["email"],
        "name": "Zhang San",
        "country_code": body.get("region", "CN"),
        "entity_type": "INDIVIDUAL",
        "phone_district": "CN",
        "phone": "13800138000",
        "identifier": str(uuid.uuid4()),
        "status": "INIT",
    }


@router.post("/llg-accounts/authorize")
async def authorize_account(request: Request):
    return {"authorization_code": f"AUTH_{uuid.uuid4().hex[:16].upper()}"}
