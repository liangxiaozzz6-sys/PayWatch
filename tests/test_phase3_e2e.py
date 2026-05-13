"""Phase 3 端到端测试：Agent Tools -> LianLian Mock Server

通过 FastAPI TestClient 模拟 HTTP 层，验证所有 Agent Tool 能正确调用 Mock Server。
"""
import json
import pytest
from fastapi.testclient import TestClient
from lianlian_mock.server import app
from lianlian.factory import get_lianlian_client

test_client = TestClient(app)
client = get_lianlian_client()


class MockHTTPClient:
    """将 LianLianClient 的 HTTP 请求路由到 FastAPI TestClient"""

    def __init__(self):
        self.base_url = "/gateway/v2"

    def get(self, path, headers=None, params=None):
        return test_client.get(self.base_url + path, headers=headers, params=params)

    def post(self, path, headers=None, content=None):
        body = json.loads(content) if content else None
        return test_client.post(self.base_url + path, headers=headers, json=body)

    def delete(self, path, headers=None):
        return test_client.delete(self.base_url + path, headers=headers)

    def close(self):
        pass


client._http = MockHTTPClient()
client._base_url = ""

from tools.base import get_tool
from data.lianlian_provider import LianLianProvider


def run_tool(name: str, kwargs: dict) -> dict | None:
    """执行工具并返回解析后的 JSON 结果"""
    tool = get_tool(name)
    assert tool is not None, f"Tool {name} not found"
    result_str = tool.execute(**kwargs)
    result = json.loads(result_str)
    return result


def assert_no_error(result):
    """断言结果中没有 error 字段"""
    if result is None:
        return
    if isinstance(result, dict):
        assert "error" not in result, f"Got error: {result.get('error')}"


# ============ LianLianProvider ============

class TestLianLianProvider:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.provider = LianLianProvider()
        self.provider._client = client

    def test_get_balances(self):
        balances = self.provider.get_balances()
        assert len(balances) == 4
        currencies = {b.currency for b in balances}
        assert "USD" in currencies
        assert "CNY" in currencies

    def test_get_balances_filter(self):
        balances = self.provider.get_balances("USD")
        assert len(balances) == 1
        assert balances[0].currency == "USD"
        assert balances[0].available == 12580.50

    def test_get_transactions(self):
        txns = self.provider.get_transactions(days=7)
        assert len(txns) > 0
        for txn in txns:
            assert txn.amount > 0
            assert txn.currency in ("USD", "EUR", "GBP", "CNY")

    def test_get_exchange_rates_all(self):
        rates = self.provider.get_exchange_rates()
        assert len(rates) == 3
        pairs = {r.currency_pair for r in rates}
        assert pairs == {"USD/CNY", "EUR/CNY", "GBP/CNY"}

    def test_get_exchange_rates_single(self):
        rates = self.provider.get_exchange_rates("USD/CNY")
        assert len(rates) == 1
        assert rates[0].rate == 7.24

    def test_get_today_transactions(self):
        txns = self.provider.get_today_transactions()
        assert isinstance(txns, list)


# ============ Account Tool ============

class TestAccountTool:
    def test_get_account(self):
        result = run_tool("lianlian_account", {"action": "get"})
        assert_no_error(result)
        assert result["status"] == "ACTIVE"

    def test_create_account(self):
        result = run_tool("lianlian_account", {"action": "create", "email": "test@test.com"})
        assert_no_error(result)
        assert "account_id" in result

    def test_corporate_kyc(self):
        result = run_tool("lianlian_account", {"action": "corporate_kyc", "region": "CN"})
        assert_no_error(result)
        assert result["status"] == "INIT"

    def test_individual_kyc(self):
        result = run_tool("lianlian_account", {"action": "individual_kyc", "region": "CN"})
        assert_no_error(result)
        assert result["status"] == "INIT"

    def test_authorize(self):
        result = run_tool("lianlian_account", {"action": "authorize", "account_id": "ACC_001"})
        assert_no_error(result)


# ============ Receiving Tool ============

class TestReceivingTool:
    def test_list_accounts(self):
        result = run_tool("lianlian_receiving", {"action": "list_accounts"})
        assert_no_error(result)

    def test_create_account(self):
        result = run_tool("lianlian_receiving", {"action": "create_account", "currency": "USD"})
        assert_no_error(result)
        assert "id" in result

    def test_get_account(self):
        result = run_tool("lianlian_receiving", {"action": "get_account", "account_id": "VBA_001"})
        assert_no_error(result)
        assert result["id"] == "VBA_001"

    def test_confirm_deposit(self):
        result = run_tool("lianlian_receiving", {
            "action": "confirm_deposit", "request_id": "R1", "deposit_id": "VBA_001"
        })
        assert_no_error(result)


# ============ Contacts Tool ============

class TestContactsTool:
    def test_list_bank(self):
        result = run_tool("lianlian_contacts", {"action": "list_bank"})
        assert_no_error(result)

    def test_create_bank(self):
        result = run_tool("lianlian_contacts", {
            "action": "create_bank", "email": "p@t.com", "nickname": "T"
        })
        assert_no_error(result)
        assert "id" in result

    def test_get_bank(self):
        result = run_tool("lianlian_contacts", {"action": "get_bank", "contact_id": "BC_001"})
        assert_no_error(result)
        assert result["id"] == "BC_001"

    def test_delete_bank(self):
        result = run_tool("lianlian_contacts", {"action": "delete_bank", "contact_id": "BC_001"})
        assert result is None or "error" not in (result if isinstance(result, dict) else {})

    def test_sign_agreement(self):
        result = run_tool("lianlian_contacts", {
            "action": "sign_agreement", "merchant_client_id": "MC_001"
        })
        assert_no_error(result)

    def test_list_network(self):
        result = run_tool("lianlian_contacts", {"action": "list_network"})
        assert_no_error(result)

    def test_get_network(self):
        result = run_tool("lianlian_contacts", {"action": "get_network", "contact_id": "NC_001"})
        assert_no_error(result)
        assert result["id"] == "NC_001"

    def test_delete_network(self):
        result = run_tool("lianlian_contacts", {"action": "delete_network", "contact_id": "NC_001"})
        assert result is None or "error" not in (result if isinstance(result, dict) else {})


# ============ Payer Tool ============

class TestPayerTool:
    def test_list(self):
        result = run_tool("lianlian_payer", {"action": "list"})
        assert_no_error(result)
        assert "page_list" in result
        assert result["total_count"] >= 1

    def test_create(self):
        result = run_tool("lianlian_payer", {"action": "create", "payer_name": "Amazon"})
        assert_no_error(result)
        assert "id" in result

    def test_get(self):
        result = run_tool("lianlian_payer", {"action": "get", "payer_id": "PAYER_001"})
        assert_no_error(result)
        assert result["id"] == "PAYER_001"

    def test_delete(self):
        result = run_tool("lianlian_payer", {"action": "delete", "payer_id": "PAYER_001"})
        assert result is None or "error" not in (result if isinstance(result, dict) else {})


# ============ Beneficiary Tool ============

class TestBeneficiaryTool:
    def test_list(self):
        result = run_tool("lianlian_beneficiary", {"action": "list"})
        assert_no_error(result)

    def test_create(self):
        result = run_tool("lianlian_beneficiary", {
            "action": "create", "beneficiary_type": "BANK_ACCOUNT"
        })
        assert_no_error(result)
        assert "id" in result

    def test_get(self):
        result = run_tool("lianlian_beneficiary", {"action": "get", "beneficiary_id": "BEN_001"})
        assert_no_error(result)
        assert result["id"] == "BEN_001"

    def test_connect(self):
        result = run_tool("lianlian_beneficiary", {
            "action": "connect", "merchant_client_id": "MC_001"
        })
        assert_no_error(result)

    def test_delete(self):
        result = run_tool("lianlian_beneficiary", {"action": "delete", "beneficiary_id": "BEN_001"})
        assert result is None or "error" not in (result if isinstance(result, dict) else {})


# ============ Payout Tool ============

class TestPayoutTool:
    def test_create(self):
        result = run_tool("lianlian_payout", {
            "action": "create", "payee_id": "BEN_001",
            "source_currency": "USD", "source_amount": "5000",
        })
        assert_no_error(result)
        assert result["status"] == "PROCESSING"

    def test_query(self):
        result = run_tool("lianlian_payout", {"action": "query", "request_id": "REQ_001"})
        assert_no_error(result)
        assert result["status"] == "SUCCESS"

    def test_lock_fx(self):
        result = run_tool("lianlian_payout", {
            "action": "lock_fx", "sell_currency": "USD", "buy_currency": "CNY"
        })
        assert_no_error(result)
        assert float(result["rate"]) > 0


# ============ Withdraw Tool ============

class TestWithdrawTool:
    def test_create(self):
        result = run_tool("lianlian_withdraw", {
            "action": "create", "beneficiary_id": "BEN_001",
            "withdraw_currency": "USD", "withdraw_amount": "10000",
        })
        assert_no_error(result)
        assert result["status"] == "PROCESSING"

    def test_query(self):
        result = run_tool("lianlian_withdraw", {"action": "query", "request_id": "WD_001"})
        assert_no_error(result)
        assert result["status"] == "SUCCESS"


# ============ Estimate Tool ============

class TestEstimateTool:
    def test_calculate(self):
        result = run_tool("lianlian_estimate", {
            "action": "calculate", "pay_currency": "USD",
            "pay_amount": "5000", "send_currency": "CNY",
        })
        assert_no_error(result)
        assert result["conversion"]["rate"] == "7.2400"
        assert float(result["conversion"]["buy_amount"]) > 0


# ============ Payment Tool ============

class TestPaymentTool:
    def test_create_url(self):
        result = run_tool("lianlian_payment", {
            "action": "create_url", "amount": "100", "currency": "USD"
        })
        assert_no_error(result)
        assert "request_payment_url" in result

    def test_query(self):
        result = run_tool("lianlian_payment", {"action": "query", "request_id": "PAY_001"})
        assert_no_error(result)
        assert result["status"] == "PAID"

    def test_cancel(self):
        result = run_tool("lianlian_payment", {"action": "cancel", "request_id": "PAY_001"})
        assert_no_error(result)
        assert result["result"] is True

    def test_create_refund(self):
        result = run_tool("lianlian_payment", {
            "action": "create_refund", "request_payment_id": "PAY_001",
            "send_currency": "USD", "send_amount": "50",
        })
        assert_no_error(result)

    def test_query_refund(self):
        result = run_tool("lianlian_payment", {"action": "query_refund", "request_id": "RF_001"})
        assert_no_error(result)
        assert result["status"] == "SUCCESS"


# ============ Card Tool ============

class TestCardTool:
    def test_open_service(self):
        result = run_tool("lianlian_card", {"action": "open_service"})
        assert_no_error(result)

    def test_apply(self):
        result = run_tool("lianlian_card", {"action": "apply", "card_name": "Ads Card"})
        assert_no_error(result)
        assert "card_id" in result

    def test_list(self):
        result = run_tool("lianlian_card", {"action": "list"})
        assert_no_error(result)

    def test_details(self):
        result = run_tool("lianlian_card", {"action": "details", "card_id": "CARD_001"})
        assert_no_error(result)
        assert result["card_id"] == "CARD_001"

    def test_sensitive_details(self):
        result = run_tool("lianlian_card", {"action": "sensitive_details", "card_id": "CARD_001"})
        assert_no_error(result)
        assert "card_number" in result

    def test_set_limits(self):
        result = run_tool("lianlian_card", {
            "action": "set_limits", "card_id": "CARD_001", "daily_limit": "5000"
        })
        assert_no_error(result)

    def test_cancel(self):
        result = run_tool("lianlian_card", {"action": "cancel", "card_id": "CARD_001"})
        assert_no_error(result)
        assert result["status"] == "CANCELLED"

    def test_authorizations(self):
        result = run_tool("lianlian_card", {"action": "authorizations"})
        assert_no_error(result)

    def test_settlements(self):
        result = run_tool("lianlian_card", {"action": "settlements"})
        assert_no_error(result)


# ============ Transaction Tool ============

class TestTransactionTool:
    def test_query_all(self):
        result = run_tool("lianlian_transaction", {"action": "query"})
        assert_no_error(result)
        assert result["total_count"] == 5
        assert len(result["data"]) == 5

    def test_query_by_type(self):
        result = run_tool("lianlian_transaction", {"action": "query", "type": "PAYOUT"})
        assert_no_error(result)
        assert result["total_count"] == 2
        for txn in result["data"]:
            assert txn["type"] == "PAYOUT"

    def test_query_by_status(self):
        result = run_tool("lianlian_transaction", {"action": "query", "status": "SUCCESS"})
        assert_no_error(result)
        assert result["total_count"] == 4

    def test_query_by_currency(self):
        result = run_tool("lianlian_transaction", {"action": "query", "currency": "EUR"})
        assert_no_error(result)
        assert result["total_count"] == 1


# ============ Settlement Tool ============

class TestSettlementTool:
    def test_create_payment(self):
        result = run_tool("lianlian_settlement", {
            "action": "create_payment", "amount": "99.99", "currency": "USD"
        })
        assert_no_error(result)
        assert "payment_request_url" in result

    def test_query_payment(self):
        result = run_tool("lianlian_settlement", {
            "action": "query_payment", "request_id": "ACQ_001"
        })
        assert_no_error(result)
        assert result["payment_status"] == "SUCCESS"

    def test_create_refund(self):
        result = run_tool("lianlian_settlement", {
            "action": "create_refund", "request_payment_id": "ACQ_001",
            "send_currency": "USD", "send_amount": "30",
        })
        assert_no_error(result)

    def test_report(self):
        result = run_tool("lianlian_settlement", {"action": "report"})
        assert_no_error(result)
        assert "page_list" in result
        assert result["page_list"][0]["total_payments"] == 150
