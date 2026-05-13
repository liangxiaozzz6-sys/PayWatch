"""连连支付 Mock Server 全接口 pytest 测试"""
import base64
import pytest
from fastapi.testclient import TestClient
from lianlian_mock.server import app

client = TestClient(app)
creds = base64.b64encode(b"test_client:test_secret").decode()
AUTH_HEADERS = {
    "Authorization": f"Basic {creds}",
    "LLPAY-Signature": "t=1714521600&v=mock_sig_value",
}


def api_get(path, headers=None):
    return client.get(path, headers=headers or AUTH_HEADERS)


def api_post(path, body=None, headers=None):
    return client.post(path, headers=headers or AUTH_HEADERS, json=body or {})


def api_delete(path, headers=None):
    return client.delete(path, headers=headers or AUTH_HEADERS)


PREFIX = "/gateway/v2"


# ============ Health ============

class TestHealth:
    def test_health_check(self):
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"


# ============ Security ============

class TestSecurity:
    def test_no_auth_returns_401(self):
        r = client.get(f"{PREFIX}/llg-balances")
        assert r.status_code == 401


# ============ OAuth2.0 ============

class TestOAuth:
    def test_get_token(self):
        r = api_get(f"{PREFIX}/llg-oauth2/token")
        assert r.status_code == 200
        data = r.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["expires_in"] == 7200


# ============ Accounts ============

class TestAccounts:
    def test_create_account(self):
        r = api_post(f"{PREFIX}/llg-accounts/account", {
            "email": "test@test.com", "country_code": "US", "entity_type": "CORPORATE"
        })
        assert r.status_code == 200
        assert "account_id" in r.json()

    def test_get_account(self):
        r = api_get(f"{PREFIX}/llg-accounts/account")
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "ACTIVE"
        assert data["kyc_status"] == "ACCEPTED"

    def test_create_related_account(self):
        r = api_post(f"{PREFIX}/llg-accounts/relate/account", {"account_id": "ACC_001"})
        assert r.status_code == 200

    def test_corporate_kyc(self):
        r = api_post(f"{PREFIX}/llg-accounts/corporate", {"region": "CN"})
        assert r.status_code == 200
        assert r.json()["status"] == "INIT"

    def test_individual_kyc(self):
        r = api_post(f"{PREFIX}/llg-accounts/individual", {"region": "CN"})
        assert r.status_code == 200
        assert r.json()["status"] == "INIT"

    def test_authorize(self):
        r = api_post(f"{PREFIX}/llg-accounts/authorize", {
            "account_id": "ACC_001", "client_id": "CL_001"
        })
        assert r.status_code == 200
        assert "authorization_code" in r.json()


# ============ Balance ============

class TestBalance:
    def test_get_balances(self):
        r = api_get(f"{PREFIX}/llg-balances")
        assert r.status_code == 200
        data = r.json()
        assert len(data) == 4
        currencies = {b["currency"] for b in data}
        assert currencies == {"USD", "EUR", "GBP", "CNY"}

    def test_balance_fields(self):
        r = api_get(f"{PREFIX}/llg-balances")
        usd = next(b for b in r.json() if b["currency"] == "USD")
        assert usd["available_amount"] == "12580.50"
        assert usd["pending_amount"] == "3200.00"
        assert usd["reserved_amount"] == "500.00"


# ============ Receiving / VBA ============

class TestReceiving:
    def test_create_vba(self):
        r = api_post(f"{PREFIX}/llg-receiving/accounts", {
            "country_code": "US", "currency": "USD", "receive_category": ["ECOMMERCE"]
        })
        assert r.status_code == 200
        assert "id" in r.json()

    def test_list_vba(self):
        r = api_get(f"{PREFIX}/llg-receiving/accounts")
        assert r.status_code == 200
        data = r.json()
        assert isinstance(data, list) or "id" in data

    def test_get_vba(self):
        r = api_get(f"{PREFIX}/llg-receiving/accounts/VBA_001")
        assert r.status_code == 200
        data = r.json()
        assert data["id"] == "VBA_001"
        assert data["status"] == "ACTIVE"

    def test_confirm_deposit(self):
        r = api_post(f"{PREFIX}/llg-receivings/deposit", {
            "request_id": "R1", "id": "VBA_001",
            "business_type": "ECOMMERCE", "action_type": "PROCESS"
        })
        assert r.status_code == 200


# ============ Contacts - Bank ============

class TestBankContacts:
    def test_list_bank_contacts(self):
        r = api_get(f"{PREFIX}/llg-contacts/bank/list")
        assert r.status_code == 200

    def test_get_bank_contact(self):
        r = api_get(f"{PREFIX}/llg-contacts/bank/BC_001")
        assert r.status_code == 200
        assert r.json()["id"] == "BC_001"

    def test_create_bank_contact(self):
        r = api_post(f"{PREFIX}/llg-contacts/bank", {
            "email": "p@test.com", "nickname": "Test"
        })
        assert r.status_code == 200
        assert "id" in r.json()

    def test_get_bank_by_merchant_id(self):
        r = api_get(f"{PREFIX}/llg-contacts/bank/merchant-client-id/MC_001")
        assert r.status_code == 200

    def test_delete_bank_contact(self):
        r = api_delete(f"{PREFIX}/llg-contacts/bank/BC_001")
        assert r.status_code == 200

    def test_delete_bank_by_merchant_id(self):
        r = api_delete(f"{PREFIX}/llg-contacts/bank/merchant-client-id/MC_001")
        assert r.status_code == 200


# ============ Contacts - Network ============

class TestNetworkContacts:
    def test_sign_agreement(self):
        r = api_post(f"{PREFIX}/llg-agreements/signing", {"merchant_client_id": "MC_001"})
        assert r.status_code == 200

    def test_list_network_contacts(self):
        r = api_get(f"{PREFIX}/llg-contacts/network/list")
        assert r.status_code == 200

    def test_get_network_contact(self):
        r = api_get(f"{PREFIX}/llg-contacts/network/NC_001")
        assert r.status_code == 200
        assert r.json()["id"] == "NC_001"

    def test_delete_network_contact(self):
        r = api_delete(f"{PREFIX}/llg-contacts/network/NC_001")
        assert r.status_code == 200

    def test_get_network_by_merchant_id(self):
        r = api_get(f"{PREFIX}/llg-contacts/network/merchant-client-id/MC_001")
        assert r.status_code == 200

    def test_delete_network_by_merchant_id(self):
        r = api_delete(f"{PREFIX}/llg-contacts/network/merchant-client-id/MC_001")
        assert r.status_code == 200


# ============ Beneficiary ============

class TestBeneficiary:
    def test_connect_beneficiary(self):
        r = api_post(f"{PREFIX}/llg-beneficiary/connect", {"merchant_client_id": "MC_001"})
        assert r.status_code == 200

    def test_create_beneficiary(self):
        r = api_post(f"{PREFIX}/llg-beneficiary", {
            "beneficiary_type": "BANK_ACCOUNT",
            "merchant_client_id": "MC_001",
            "entity_type": "CORPORATE",
        })
        assert r.status_code == 200
        assert "id" in r.json()

    def test_get_beneficiary(self):
        r = api_get(f"{PREFIX}/llg-beneficiary/BEN_001")
        assert r.status_code == 200
        assert r.json()["id"] == "BEN_001"

    def test_delete_beneficiary(self):
        r = api_delete(f"{PREFIX}/llg-beneficiary/BEN_001")
        assert r.status_code == 200

    def test_list_beneficiaries(self):
        r = api_post(f"{PREFIX}/llg-beneficiary/list", {
            "beneficiary_type": "BANK_ACCOUNT", "page": 0, "page_size": 20
        })
        assert r.status_code == 200

    def test_get_beneficiary_by_merchant_id(self):
        r = api_get(f"{PREFIX}/llg-beneficiary/merchant-client-id/MC_001")
        assert r.status_code == 200

    def test_delete_beneficiary_by_merchant_id(self):
        r = api_delete(f"{PREFIX}/llg-beneficiary/merchant-client-id/MC_001")
        assert r.status_code == 200


# ============ Payer ============

class TestPayer:
    def test_create_payer(self):
        r = api_post(f"{PREFIX}/llg-contacts/payer", {
            "merchant_client_id": "MC_P1",
            "payer_type": "INDIVIDUAL",
            "payer_name": "Test",
        })
        assert r.status_code == 200
        assert "id" in r.json()

    def test_get_payer(self):
        r = api_get(f"{PREFIX}/llg-contacts/payer/PAYER_001")
        assert r.status_code == 200
        assert r.json()["id"] == "PAYER_001"

    def test_delete_payer(self):
        r = api_delete(f"{PREFIX}/llg-contacts/payer/PAYER_001")
        assert r.status_code == 200

    def test_get_payer_by_merchant_id(self):
        r = api_get(f"{PREFIX}/llg-contacts/payer/merchant-client-id/MC_P1")
        assert r.status_code == 200

    def test_delete_payer_by_merchant_id(self):
        r = api_delete(f"{PREFIX}/llg-contacts/payer/merchant-client-id/MC_P1")
        assert r.status_code == 200

    def test_list_payers(self):
        r = api_get(f"{PREFIX}/llg-contacts/payer/list")
        assert r.status_code == 200
        data = r.json()
        assert "page_list" in data
        assert data["total_count"] >= 1


# ============ Payouts ============

class TestPayouts:
    def test_create_payout(self):
        r = api_post(f"{PREFIX}/llg-payouts", {
            "request_id": "REQ_T1", "payee_id": "BEN_001",
            "source_currency": "USD", "source_amount": "5000",
        })
        assert r.status_code == 200
        assert r.json()["status"] == "PROCESSING"

    def test_get_payout(self):
        r = api_get(f"{PREFIX}/llg-payouts/REQ_T1")
        assert r.status_code == 200
        assert r.json()["status"] == "SUCCESS"

    def test_lock_fx(self):
        r = api_post(f"{PREFIX}/llg-conversions/lockfx", {
            "sell_currency": "USD", "buy_currency": "CNY", "validity": "T_0"
        })
        assert r.status_code == 200
        data = r.json()
        assert "rate" in data
        assert float(data["rate"]) > 0


# ============ Withdraw ============

class TestWithdraw:
    def test_create_withdraw(self):
        r = api_post(f"{PREFIX}/llg-withdraw", {
            "request_id": "WD_T1", "beneficiary_id": "BEN_001",
            "withdraw_currency": "USD", "withdraw_amount": "10000",
        })
        assert r.status_code == 200
        assert r.json()["status"] == "PROCESSING"

    def test_get_withdraw(self):
        r = api_get(f"{PREFIX}/llg-withdraw/WD_T1")
        assert r.status_code == 200
        assert r.json()["status"] == "SUCCESS"


# ============ Estimate ============

class TestEstimate:
    def test_estimate_usd_cny(self):
        r = api_post(f"{PREFIX}/llg-estimate", {
            "transaction_type": "WITHDRAW",
            "pay_currency": "USD", "pay_amount": "1000",
            "send_currency": "CNY",
        })
        assert r.status_code == 200
        data = r.json()
        assert data["conversion"]["rate"] == "7.2400"
        assert data["conversion"]["buy_amount"] == "7240.00"
        assert data["fee"]["amount"] == "25.00"

    def test_estimate_eur_cny(self):
        r = api_post(f"{PREFIX}/llg-estimate", {
            "transaction_type": "WITHDRAW",
            "pay_currency": "EUR", "pay_amount": "1000",
            "send_currency": "CNY",
        })
        assert r.status_code == 200
        assert r.json()["conversion"]["rate"] == "7.8500"


# ============ Transactions ============

class TestTransactions:
    def test_list_all_transactions(self):
        r = api_get(f"{PREFIX}/llg-transactions")
        assert r.status_code == 200
        data = r.json()
        assert data["total_count"] == 5
        assert len(data["data"]) == 5

    def test_filter_by_type(self):
        r = api_get(f"{PREFIX}/llg-transactions?type=PAYOUT")
        assert r.status_code == 200
        data = r.json()
        assert data["total_count"] == 2
        for txn in data["data"]:
            assert txn["type"] == "PAYOUT"

    def test_filter_by_status(self):
        r = api_get(f"{PREFIX}/llg-transactions?status=PROCESSING")
        assert r.status_code == 200
        data = r.json()
        assert data["total_count"] == 1
        assert data["data"][0]["type"] == "WITHDRAW"

    def test_filter_by_currency(self):
        r = api_get(f"{PREFIX}/llg-transactions?currency=EUR")
        assert r.status_code == 200
        data = r.json()
        assert data["total_count"] == 1

    def test_pagination(self):
        r = api_get(f"{PREFIX}/llg-transactions?page=0&page_size=2")
        assert r.status_code == 200
        data = r.json()
        assert len(data["data"]) == 2
        assert data["total_count"] == 5


# ============ Payments ============

class TestPayments:
    def test_create_payment_url(self):
        r = api_post(f"{PREFIX}/llg-request-payments/url", {
            "request_id": "PAY_T1", "amount": "100", "currency": "USD"
        })
        assert r.status_code == 200
        assert "request_payment_url" in r.json()

    def test_get_payment(self):
        r = api_get(f"{PREFIX}/llg-request-payments/PAY_T1")
        assert r.status_code == 200
        assert r.json()["status"] == "PAID"

    def test_cancel_payment(self):
        r = api_post(f"{PREFIX}/llg-request-payments/cancel", {"request_id": "PAY_T1"})
        assert r.status_code == 200
        assert r.json()["result"] is True

    def test_create_refund(self):
        r = api_post(f"{PREFIX}/llg-receipt/refund", {
            "request_id": "RF_T1", "request_payment_id": "PAY_001",
            "send_currency": "USD", "send_amount": "50",
        })
        assert r.status_code == 200

    def test_get_refund(self):
        r = api_get(f"{PREFIX}/llg-receipt/refund/RF_T1")
        assert r.status_code == 200
        assert r.json()["status"] == "SUCCESS"


# ============ Acceptance (Acquire) ============

class TestAcceptance:
    def test_create_acquire_payment(self):
        r = api_post(f"{PREFIX}/acquire-request-payment/url", {
            "request_id": "ACQ_T1", "amount": "99.99", "currency": "USD"
        })
        assert r.status_code == 200
        assert "payment_request_url" in r.json()

    def test_get_acquire_payment(self):
        r = api_get(f"{PREFIX}/acquire-request-payment/ACQ_T1")
        assert r.status_code == 200
        assert r.json()["payment_status"] == "SUCCESS"

    def test_cancel_acquire_payment(self):
        r = api_post(f"{PREFIX}/acquire-request-payment/cancel", {"request_id": "ACQ_T1"})
        assert r.status_code == 200

    def test_create_acquire_refund(self):
        r = api_post(f"{PREFIX}/acquire-payment/refund", {
            "request_id": "ARF_T1", "request_payment_id": "ACQ_001",
            "send_currency": "USD", "send_amount": "30",
        })
        assert r.status_code == 200

    def test_get_acquire_refund(self):
        r = api_get(f"{PREFIX}/acquire-payment/refund/ARF_T1")
        assert r.status_code == 200
        assert r.json()["status"] == "SUCCESS"

    def test_settlement_report(self):
        r = api_post(f"{PREFIX}/acquire-settlement-report", {"page": 0, "page_size": 10})
        assert r.status_code == 200
        data = r.json()
        assert "page_list" in data
        assert data["page_list"][0]["total_payments"] == 150


# ============ Cards ============

class TestCards:
    def test_open_service(self):
        r = api_post(f"{PREFIX}/service/agreement", {
            "agreed_to_terms_and_conditions": True, "agreement_id": "AGR_1"
        })
        assert r.status_code == 200

    def test_apply_card(self):
        r = api_post(f"{PREFIX}/cards", {"card_name": "Test Card", "currency": "USD"})
        assert r.status_code == 200
        assert "card_id" in r.json()

    def test_set_limits(self):
        r = api_post(f"{PREFIX}/cards/limits", {"card_id": "CARD_001", "daily_limit": "3000"})
        assert r.status_code == 200

    def test_cancel_card(self):
        r = api_post(f"{PREFIX}/cards/cancel", {"card_id": "CARD_001"})
        assert r.status_code == 200
        assert r.json()["status"] == "CANCELLED"

    def test_list_cards(self):
        r = api_get(f"{PREFIX}/cards/list")
        assert r.status_code == 200

    def test_card_details(self):
        r = api_get(f"{PREFIX}/cards/details/CARD_001")
        assert r.status_code == 200
        data = r.json()
        assert data["card_id"] == "CARD_001"
        assert data["status"] == "ACTIVE"

    def test_sensitive_details(self):
        r = api_get(f"{PREFIX}/cards/sensitive/details/CARD_001")
        assert r.status_code == 200
        data = r.json()
        assert "card_number" in data

    def test_sensitive_url(self):
        r = api_get(f"{PREFIX}/cards/sensitive/details/url/CARD_001")
        assert r.status_code == 200
        data = r.json()
        assert data["card_id"] == "CARD_001"
        assert "card_number" in data

    def test_authorizations(self):
        r = api_get(f"{PREFIX}/cards/authorizations")
        assert r.status_code == 200

    def test_settlements(self):
        r = api_get(f"{PREFIX}/cards/settlement")
        assert r.status_code == 200


# ============ Files ============

class TestFiles:
    def test_upload_file(self):
        r = api_post("/api/v1/files/upload", {"id": "test"})
        assert r.status_code == 200

    def test_download_file(self):
        r = api_post("/api/v1/files/download", {"id": "FILE_001"})
        assert r.status_code == 200

    def test_download_report_token(self):
        r = api_post("/api/v1/reports/download/token", {"id": "STL_001"})
        assert r.status_code == 200


# ============ Documents ============

class TestDocuments:
    def test_create_document(self):
        r = api_post(f"{PREFIX}/llg-document/transaction/document", {
            "request_id": "DOC_T1", "business_type": "ECOMMERCE",
            "purpose": "PAYOUT", "trade_currency": "USD", "trade_amount": "25000",
        })
        assert r.status_code == 200

    def test_get_document(self):
        r = api_get(f"{PREFIX}/llg-document/transaction/document/TDOC_001")
        assert r.status_code == 200

    def test_list_documents(self):
        r = api_get(f"{PREFIX}/llg-document/transaction/document/list")
        assert r.status_code == 200

    def test_get_quota(self):
        r = api_get(f"{PREFIX}/llg-document/quota")
        assert r.status_code == 200
