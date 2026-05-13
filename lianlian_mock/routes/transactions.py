"""交易查询接口"""
import time
from fastapi import APIRouter, Request

router = APIRouter(tags=["Transactions"])

_NOW = int(time.time())
_DAY = 86400

MOCK_TRANSACTIONS = [
    {
        "id": "TXN_001",
        "request_id": "REQ_001",
        "business_order_id": "BIZ_001",
        "amount": "5230.00",
        "currency": "USD",
        "name": "Amazon US Payout",
        "type": "PAYOUT",
        "user_id": "USER_001",
        "status": "SUCCESS",
        "create_time": _NOW - _DAY,
    },
    {
        "id": "TXN_002",
        "request_id": "REQ_002",
        "business_order_id": "BIZ_002",
        "amount": "3150.00",
        "currency": "EUR",
        "name": "Shopify EU Settlement",
        "type": "RECEIVING",
        "user_id": "USER_001",
        "status": "SUCCESS",
        "create_time": _NOW - 2 * _DAY,
    },
    {
        "id": "TXN_003",
        "request_id": "REQ_003",
        "business_order_id": "BIZ_003",
        "amount": "10000.00",
        "currency": "USD",
        "name": "Withdrawal to Bank",
        "type": "WITHDRAW",
        "user_id": "USER_001",
        "status": "PROCESSING",
        "create_time": _NOW - 3 * _DAY,
    },
    {
        "id": "TXN_004",
        "request_id": "REQ_004",
        "business_order_id": "BIZ_004",
        "amount": "2800.00",
        "currency": "GBP",
        "name": "eBay UK Payout",
        "type": "PAYOUT",
        "user_id": "USER_001",
        "status": "SUCCESS",
        "create_time": _NOW - 4 * _DAY,
    },
    {
        "id": "TXN_005",
        "request_id": "REQ_005",
        "business_order_id": "BIZ_005",
        "amount": "1500.00",
        "currency": "USD",
        "name": "Refund - Order #12345",
        "type": "REFUND",
        "user_id": "USER_001",
        "status": "SUCCESS",
        "create_time": _NOW - 5 * _DAY,
    },
]


@router.get("/llg-transactions")
async def list_transactions(request: Request):
    params = dict(request.query_params)
    results = MOCK_TRANSACTIONS

    if params.get("type"):
        results = [t for t in results if t["type"] == params["type"]]
    if params.get("status"):
        results = [t for t in results if t["status"] == params["status"]]
    if params.get("currency"):
        results = [t for t in results if t["currency"] == params["currency"]]

    page = int(params.get("page", 0))
    page_size = int(params.get("page_size", 20))
    start = page * page_size
    end = start + page_size

    return {"data": results[start:end], "total_count": len(results)}
