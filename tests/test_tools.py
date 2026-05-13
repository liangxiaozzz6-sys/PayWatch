"""工具层测试"""
import json
from unittest.mock import patch, MagicMock

from tools.base import get_all_tools, get_tool
from tools.balance import BalanceTool
from tools.transactions import TransactionsTool
from tools.report import ReportTool
from tools.alert import AlertTool
from tools.profile import ProfileTool


class TestToolRegistry:
    def test_all_tools_registered(self):
        tools = get_all_tools()
        names = [t.name for t in tools]
        assert "get_balance" in names
        assert "get_transactions" in names
        assert "get_exchange_rate" in names
        assert "exchange_strategy" in names
        assert "get_report" in names
        assert "check_alerts" in names
        assert "_fetch_profile" in names

    def test_get_tool_by_name(self):
        tool = get_tool("get_balance")
        assert tool is not None
        assert isinstance(tool, BalanceTool)

    def test_get_nonexistent_tool(self):
        tool = get_tool("nonexistent")
        assert tool is None

    def test_tool_schema_format(self):
        tool = get_tool("get_balance")
        schema = tool.to_function_schema()
        assert schema["type"] == "function"
        assert schema["function"]["name"] == "get_balance"
        assert "description" in schema["function"]
        assert "parameters" in schema["function"]


class TestBalanceTool:
    def test_execute_all_currencies(self):
        tool = BalanceTool()
        result = json.loads(tool.execute())
        assert isinstance(result, list)
        assert len(result) == 3
        for item in result:
            assert "currency" in item
            assert "available" in item
            assert "frozen" in item
            assert "pending" in item
            assert "total" in item

    def test_execute_specific_currency(self):
        tool = BalanceTool()
        result = json.loads(tool.execute(currency="USD"))
        assert len(result) == 1
        assert result[0]["currency"] == "USD"
        assert result[0]["available"] == 12580.50

    def test_execute_nonexistent_currency(self):
        tool = BalanceTool()
        result = json.loads(tool.execute(currency="JPY"))
        assert "message" in result


class TestTransactionsTool:
    def test_execute_default(self):
        tool = TransactionsTool()
        result = json.loads(tool.execute())
        assert "total_count" in result
        assert "total_amount" in result
        assert "transactions" in result
        assert isinstance(result["transactions"], list)

    def test_execute_limits_to_20(self):
        tool = TransactionsTool()
        result = json.loads(tool.execute(days=30))
        assert len(result["transactions"]) <= 20

    def test_execute_by_platform(self):
        tool = TransactionsTool()
        result = json.loads(tool.execute(days=30, platform="Amazon US"))
        for t in result["transactions"]:
            assert t["platform"] == "Amazon US"

    def test_execute_by_status(self):
        tool = TransactionsTool()
        result = json.loads(tool.execute(days=30, status="arrived"))
        for t in result["transactions"]:
            assert t["status"] == "arrived"

    def test_transaction_fields(self):
        tool = TransactionsTool()
        result = json.loads(tool.execute(days=30))
        if result["transactions"]:
            t = result["transactions"][0]
            assert "id" in t
            assert "platform" in t
            assert "currency" in t
            assert "amount" in t
            assert "fee" in t
            assert "net_amount" in t
            assert "status" in t
            assert "expected_date" in t


class TestReportTool:
    def test_execute_month(self):
        tool = ReportTool()
        result = json.loads(tool.execute(period="month"))
        assert result["period"] == "month"
        assert "total_transactions" in result
        assert "total_orders" in result
        assert "by_platform" in result
        assert "by_currency" in result
        assert "total_fee" in result
        assert "total_cny_equivalent" in result

    def test_execute_week(self):
        tool = ReportTool()
        result = json.loads(tool.execute(period="week"))
        assert result["period"] == "week"

    def test_report_amounts_are_rounded(self):
        tool = ReportTool()
        result = json.loads(tool.execute(period="month"))
        for currency, amount in result["by_currency"].items():
            assert amount == round(amount, 2)


class TestAlertTool:
    def test_execute_default(self):
        tool = AlertTool()
        result = json.loads(tool.execute())
        assert "scan_period_days" in result
        assert "total_alerts" in result
        assert "alerts" in result
        assert "scanned_at" in result
        assert result["scan_period_days"] == 7

    def test_execute_custom_days(self):
        tool = AlertTool()
        result = json.loads(tool.execute(days=30))
        assert result["scan_period_days"] == 30

    def test_alert_structure(self):
        tool = AlertTool()
        result = json.loads(tool.execute(days=30))
        for alert in result["alerts"]:
            assert "type" in alert
            assert "severity" in alert
            assert "message" in alert
            assert alert["type"] in ("abnormal_transaction", "overdue_payment", "amount_deviation")
            assert alert["severity"] in ("high", "medium", "low")


class TestProfileTool:
    @patch("tools.profile.UserProfile")
    def test_execute_returns_values(self, mock_profile_cls):
        mock_instance = MagicMock()
        mock_instance.get_values.return_value = {"exchange_preference": "conservative"}
        mock_profile_cls.return_value = mock_instance

        tool = ProfileTool()
        result = json.loads(tool.execute(keys=["exchange_preference"]))
        assert result == {"exchange_preference": "conservative"}

    @patch("tools.profile.UserProfile")
    def test_execute_empty_keys(self, mock_profile_cls):
        mock_instance = MagicMock()
        mock_instance.get_values.return_value = {}
        mock_profile_cls.return_value = mock_instance

        tool = ProfileTool()
        result = json.loads(tool.execute(keys=[]))
        assert "message" in result
