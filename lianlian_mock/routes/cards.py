"""虚拟信用卡接口"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Request

router = APIRouter(tags=["Cards"])

MOCK_CARD = {
    "card_id": "CARD_001",
    "card_name": "Marketing Ads Card",
    "contact_email": "finance@example.com",
    "currency": "USD",
    "per_transaction_limit": "500.00",
    "daily_limit": "2000.00",
    "monthly_limit": "10000.00",
    "accumulated_spend_limit": "50000.00",
    "status": "ACTIVE",
    "card_number": "4111111111111111",
    "create_time": "2024-02-01T10:00:00Z",
}


@router.post("/service/agreement")
async def open_card_service(request: Request):
    body = await request.json()
    return {
        "status": "ACTIVE",
        "payment_method": body.get("payment_method", []),
        "create_time": datetime.now().isoformat() + "Z",
    }


@router.post("/cards")
async def apply_card(request: Request):
    body = await request.json()
    return {
        "card_id": f"CARD_{uuid.uuid4().hex[:8].upper()}",
        "card_name": body.get("card_name", "New Card"),
        "contact_email": body.get("contact_email", ""),
        "currency": body.get("currency", "USD"),
        "per_transaction_limit": body.get("per_transaction_limit", "500.00"),
        "daily_limit": body.get("daily_limit", "2000.00"),
        "monthly_limit": body.get("monthly_limit", "10000.00"),
        "accumulated_spend_limit": body.get("accumulated_spend_limit", "50000.00"),
        "status": "APPLYING",
        "card_number": "",
        "create_time": datetime.now().isoformat() + "Z",
    }


@router.post("/cards/limits")
async def set_card_limits(request: Request):
    body = await request.json()
    return {
        **MOCK_CARD,
        "card_id": body.get("card_id", MOCK_CARD["card_id"]),
        "per_transaction_limit": body.get("per_transaction_limit", MOCK_CARD["per_transaction_limit"]),
        "daily_limit": body.get("daily_limit", MOCK_CARD["daily_limit"]),
        "monthly_limit": body.get("monthly_limit", MOCK_CARD["monthly_limit"]),
        "accumulated_spend_limit": body.get("accumulated_spend_limit", MOCK_CARD["accumulated_spend_limit"]),
    }


@router.post("/cards/cancel")
async def cancel_card(request: Request):
    body = await request.json()
    return {**MOCK_CARD, "card_id": body.get("card_id", ""), "status": "CANCELLED"}


@router.get("/cards/list")
async def list_cards(request: Request):
    return {"page_list": [MOCK_CARD], "total_count": 1}


@router.get("/cards/details/{card_id}")
def get_card_details(card_id: str):
    return {**MOCK_CARD, "card_id": card_id}


@router.get("/cards/sensitive/details/{card_id}")
def get_card_sensitive(card_id: str):
    return {
        "card_id": card_id,
        "card_name": MOCK_CARD["card_name"],
        "card_number": "4111111111111111",
        "currency": "USD",
        "cvv": "123",
        "expiry_date": "12/2027",
    }


@router.get("/cards/sensitive/details/url/{card_id}")
def get_card_sensitive_url(card_id: str):
    return {
        **MOCK_CARD,
        "card_id": card_id,
        "return_url": f"https://mock.lianlian.com/cards/view/{card_id}",
    }


@router.get("/cards/authorizations")
async def list_card_authorizations(request: Request):
    return {
        "page_list": [
            {
                "id": "AUTH_001",
                "original_id": "",
                "card_id": "CARD_001",
                "card_name": "Marketing Ads Card",
                "status": "SUCCESS",
                "merchant_category_code": "5411",
                "merchant_name": "Google Ads",
                "transaction_currency": "USD",
                "transaction_amount": "150.00",
                "auth_type": "PURCHASE",
                "failure_code": "",
                "failure_reason": "",
                "create_time": "2024-03-15T10:30:00Z",
            }
        ],
        "total_count": 1,
    }


@router.get("/cards/settlement")
async def list_card_settlements(request: Request):
    return {
        "page_list": [
            {
                "id": "CSTL_001",
                "original_id": "AUTH_001",
                "card_id": "CARD_001",
                "card_name": "Marketing Ads Card",
                "status": "SUCCESS",
                "merchant_category_code": "5411",
                "merchant_name": "Google Ads",
                "transaction_currency": "USD",
                "transaction_amount": "150.00",
                "settlement_type": "PURCHASE",
                "create_time": "2024-03-16T08:00:00Z",
            }
        ],
        "total_count": 1,
    }
