"""增强功能测试：确认流程、订阅、通知卡片、语音"""
import json
import time
from unittest.mock import patch, MagicMock, AsyncMock

import pytest

from webhook.pending_ops import PendingOps
from webhook.action_card import build_confirmation_card
from webhook.card_action_handler import handle_card_action
from webhook.notification_card import build_rate_alert_card, build_deposit_alert_card
from webhook.report_card import build_weekly_report_card
from tools.subscribe import SubscribeTool
from tools.context import set_open_id, get_open_id


class TestPendingOps:
    def test_create_and_get(self):
        ops = PendingOps(ttl=60)
        op_id = ops.create("user1", "lianlian_withdraw", {"amount": "5000"})
        op = ops.get(op_id)
        assert op is not None
        assert op["open_id"] == "user1"
        assert op["tool_name"] == "lianlian_withdraw"
        assert op["arguments"]["amount"] == "5000"

    def test_get_nonexistent(self):
        ops = PendingOps(ttl=60)
        assert ops.get("nonexistent") is None

    def test_remove(self):
        ops = PendingOps(ttl=60)
        op_id = ops.create("user1", "lianlian_payout", {"amount": "1000"})
        ops.remove(op_id)
        assert ops.get(op_id) is None

    def test_expired_op_returns_none(self):
        ops = PendingOps(ttl=1)
        op_id = ops.create("user1", "lianlian_withdraw", {})
        time.sleep(1.1)
        assert ops.get(op_id) is None


class TestActionCard:
    def test_build_withdraw_card(self):
        card_json = build_confirmation_card(
            op_id="abc123",
            action_type="withdraw",
            params={"currency": "USD", "amount": 5000, "account_name": "招商银行"},
        )
        card = json.loads(card_json)
        assert card["header"]["template"] == "orange"
        assert "确认提现" in card["header"]["title"]["content"]
        content = card["elements"][0]["text"]["content"]
        assert "USD" in content
        assert "5,000" in content

    def test_build_payout_card(self):
        card_json = build_confirmation_card(
            op_id="def456",
            action_type="payout",
            params={"currency": "EUR", "amount": 2000, "beneficiary_name": "John"},
        )
        card = json.loads(card_json)
        assert "确认付款" in card["header"]["title"]["content"]

    def test_buttons_contain_op_id(self):
        card_json = build_confirmation_card("op999", "withdraw", {"currency": "USD", "amount": 100})
        card = json.loads(card_json)
        actions = card["elements"][2]["actions"]
        confirm_val = json.loads(actions[0]["value"])
        cancel_val = json.loads(actions[1]["value"])
        assert confirm_val["op_id"] == "op999"
        assert confirm_val["action"] == "confirm"
        assert cancel_val["action"] == "cancel"


class TestCardActionHandler:
    @patch("webhook.card_action_handler.pending_ops")
    def test_confirm_executes_tool(self, mock_ops):
        mock_ops.get.return_value = {
            "open_id": "user1",
            "tool_name": "get_balance",
            "arguments": {},
        }
        action_value = json.dumps({"action": "confirm", "op_id": "op1"})
        feishu = MagicMock()
        result = handle_card_action(action_value, "user1", feishu)
        assert result is not None
        mock_ops.remove.assert_called_once_with("op1")

    @patch("webhook.card_action_handler.pending_ops")
    def test_cancel_removes_op(self, mock_ops):
        action_value = json.dumps({"action": "cancel", "op_id": "op2"})
        feishu = MagicMock()
        result = handle_card_action(action_value, "user1", feishu)
        assert result is not None
        card = json.loads(result)
        assert card["header"]["template"] == "grey"
        mock_ops.remove.assert_called_once_with("op2")

    @patch("webhook.card_action_handler.pending_ops")
    def test_expired_op_returns_error(self, mock_ops):
        mock_ops.get.return_value = None
        action_value = json.dumps({"action": "confirm", "op_id": "expired"})
        feishu = MagicMock()
        result = handle_card_action(action_value, "user1", feishu)
        card = json.loads(result)
        assert card["header"]["template"] == "red"

    @patch("webhook.card_action_handler.pending_ops")
    def test_wrong_user_rejected(self, mock_ops):
        mock_ops.get.return_value = {"open_id": "user1", "tool_name": "x", "arguments": {}}
        action_value = json.dumps({"action": "confirm", "op_id": "op3"})
        feishu = MagicMock()
        result = handle_card_action(action_value, "user2", feishu)
        card = json.loads(result)
        assert "无权" in card["elements"][0]["text"]["content"]


class TestNotificationCards:
    def test_rate_alert_card(self):
        card_json = build_rate_alert_card("USD/CNY", 7.31, 7.30, ">=")
        card = json.loads(card_json)
        assert card["header"]["template"] == "green"
        content = card["elements"][0]["text"]["content"]
        assert "7.31" in content
        assert "USD/CNY" in content

    def test_deposit_alert_card(self):
        card_json = build_deposit_alert_card("Amazon US", "USD", 8500.00)
        card = json.loads(card_json)
        assert "到账" in card["header"]["title"]["content"]

    def test_weekly_report_card(self):
        report_data = {
            "total_cny_equivalent": 89234.56,
            "total_transactions": 5,
            "by_platform": {
                "Amazon US": {"amount": 8200, "count": 3},
            },
        }
        rate_data = [
            {"currency_pair": "USD/CNY", "current_rate": 6.83, "change_7d": 0.02},
        ]
        card_json = build_weekly_report_card(report_data, rate_data)
        card = json.loads(card_json)
        assert card["header"]["template"] == "blue"


class TestToolContext:
    def test_set_and_get_open_id(self):
        set_open_id("test_user_123")
        assert get_open_id() == "test_user_123"

    def test_default_value(self):
        from tools.context import _current_open_id
        token = _current_open_id.set("__global__")
        assert get_open_id() == "__global__"
        _current_open_id.reset(token)


class TestSubscribeTool:
    @patch("tools.subscribe.get_open_id", return_value="user_sub_test")
    @patch("tools.subscribe.list_subscriptions")
    def test_list_action(self, mock_list, mock_ctx):
        mock_list.return_value = [
            {"sub_type": "rate_alert", "config": {"pair": "USD/CNY"}, "enabled": 1}
        ]
        tool = SubscribeTool()
        result = tool.execute(action="list")
        data = json.loads(result)
        assert len(data["subscriptions"]) == 1
        assert data["subscriptions"][0]["sub_type"] == "rate_alert"

    @patch("tools.subscribe.get_open_id", return_value="user_sub_test")
    @patch("tools.subscribe.add_subscription")
    def test_add_action(self, mock_add, mock_ctx):
        mock_add.return_value = 1
        tool = SubscribeTool()
        result = tool.execute(
            action="add",
            sub_type="rate_alert",
            config={"pair": "USD/CNY", "threshold": 7.30, "direction": ">="},
        )
        data = json.loads(result)
        mock_add.assert_called_once()
        assert "成功" in data["message"]


class TestAgentConfirmation:
    @patch("agent.agent.UserProfile")
    @patch("agent.agent.OpenAI")
    def test_confirmation_required_yields_event(self, mock_openai_cls, mock_profile):
        from agent.agent import PayWatchAgent

        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client

        tc = MagicMock()
        tc.id = "call_1"
        tc.function.name = "lianlian_withdraw"
        tc.function.arguments = json.dumps({"action": "create", "withdraw_amount": "5000"})

        msg_with_tools = MagicMock()
        msg_with_tools.content = None
        msg_with_tools.tool_calls = [tc]

        resp = MagicMock()
        resp.choices = [MagicMock(message=msg_with_tools)]

        mock_client.chat.completions.create.return_value = resp

        agent = PayWatchAgent()
        events = list(agent.chat_stream("帮我提现5000美元"))

        event_types = [e["type"] for e in events]
        assert "confirmation_required" in event_types

        confirm_event = next(e for e in events if e["type"] == "confirmation_required")
        assert confirm_event["tool_name"] == "lianlian_withdraw"
        assert confirm_event["arguments"]["action"] == "create"

    @patch("tools.lianlian_withdraw.get_lianlian_client")
    @patch("agent.agent.UserProfile")
    @patch("agent.agent.OpenAI")
    def test_query_action_not_blocked(self, mock_openai_cls, mock_profile, mock_ll_client):
        from agent.agent import PayWatchAgent

        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client
        mock_ll_client.return_value.get.return_value = {"status": "completed"}

        tc = MagicMock()
        tc.id = "call_1"
        tc.function.name = "lianlian_withdraw"
        tc.function.arguments = json.dumps({"action": "query", "request_id": "req123"})

        msg_with_tools = MagicMock()
        msg_with_tools.content = None
        msg_with_tools.tool_calls = [tc]

        msg_final = MagicMock()
        msg_final.content = "查询结果"
        msg_final.tool_calls = None

        resp_tools = MagicMock()
        resp_tools.choices = [MagicMock(message=msg_with_tools)]
        resp_final = MagicMock()
        resp_final.choices = [MagicMock(message=msg_final)]

        mock_client.chat.completions.create.side_effect = [resp_tools, resp_final]

        agent = PayWatchAgent()
        events = list(agent.chat_stream("查询提现状态"))

        event_types = [e["type"] for e in events]
        assert "confirmation_required" not in event_types
        assert "done" in event_types
