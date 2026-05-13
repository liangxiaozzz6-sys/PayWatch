"""账户余额接口"""
from fastapi import APIRouter

router = APIRouter(tags=["Balance"])


@router.get("/llg-balances")
def get_balances():
    return [
        {
            "currency": "USD",
            "available_amount": "12580.50",
            "pending_amount": "3200.00",
            "reserved_amount": "500.00",
        },
        {
            "currency": "EUR",
            "available_amount": "8350.20",
            "pending_amount": "1500.00",
            "reserved_amount": "0.00",
        },
        {
            "currency": "GBP",
            "available_amount": "5620.80",
            "pending_amount": "800.00",
            "reserved_amount": "200.00",
        },
        {
            "currency": "CNY",
            "available_amount": "95000.00",
            "pending_amount": "12000.00",
            "reserved_amount": "3000.00",
        },
    ]
