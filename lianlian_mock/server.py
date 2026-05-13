"""连连支付 Mock Server - 模拟连连 OpenAPI v2 所有接口"""
import uvicorn
from fastapi import FastAPI
from lianlian_mock.routes import (
    auth,
    accounts,
    balance,
    receiving,
    contacts,
    beneficiary,
    payer,
    payouts,
    withdraw,
    estimate,
    transactions,
    payments,
    acceptance,
    cards,
    files,
    documents,
)
from lianlian_mock.middleware import SignatureMiddleware

app = FastAPI(title="LianLian OpenAPI v2 Mock Server", version="2.0.0")

app.add_middleware(SignatureMiddleware)

PREFIX = "/gateway/v2"

app.include_router(auth.router, prefix=PREFIX)
app.include_router(accounts.router, prefix=PREFIX)
app.include_router(balance.router, prefix=PREFIX)
app.include_router(receiving.router, prefix=PREFIX)
app.include_router(contacts.router, prefix=PREFIX)
app.include_router(beneficiary.router, prefix=PREFIX)
app.include_router(payer.router, prefix=PREFIX)
app.include_router(payouts.router, prefix=PREFIX)
app.include_router(withdraw.router, prefix=PREFIX)
app.include_router(estimate.router, prefix=PREFIX)
app.include_router(transactions.router, prefix=PREFIX)
app.include_router(payments.router, prefix=PREFIX)
app.include_router(acceptance.router, prefix=PREFIX)
app.include_router(cards.router, prefix=PREFIX)
app.include_router(files.router)
app.include_router(documents.router, prefix=PREFIX)


@app.get("/health")
def health():
    return {"status": "ok", "service": "lianlian-mock"}


if __name__ == "__main__":
    uvicorn.run("lianlian_mock.server:app", host="0.0.0.0", port=8222, reload=True)
