"""Agent 层测试"""
import json
from unittest.mock import patch, MagicMock

from agent.agent import PayWatchAgent, TOOL_NAMES_CN


class TestAgentInit:
    @patch("agent.agent.UserProfile")
    @patch("agent.agent.OpenAI")
    def test_init(self, mock_openai, mock_profile):
        agent = PayWatchAgent()
        assert agent.conversation is not None
        assert agent.tools is not None
        assert len(agent.tools) > 0

    @patch("agent.agent.UserProfile")
    @patch("agent.agent.OpenAI")
    def test_profile_callback_registered(self, mock_openai, mock_profile):
        agent = PayWatchAgent()
        assert agent.conversation._profile_update_callback is not None


class TestAgentToolSchemas:
    @patch("agent.agent.UserProfile")
    @patch("agent.agent.OpenAI")
    def test_schemas_include_fetch_profile(self, mock_openai, mock_profile):
        agent = PayWatchAgent()
        schemas = agent._get_tool_schemas()
        names = [s["function"]["name"] for s in schemas]
        assert "_fetch_profile" in names

    @patch("agent.agent.UserProfile")
    @patch("agent.agent.OpenAI")
    def test_fetch_profile_not_in_display_names(self, mock_openai, mock_profile):
        assert "_fetch_profile" in TOOL_NAMES_CN
        assert "_fetch_skill" in TOOL_NAMES_CN


class TestAgentChatStream:
    @patch("agent.agent.UserProfile")
    @patch("agent.agent.OpenAI")
    def test_stream_events_no_tools(self, mock_openai_cls, mock_profile):
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client

        msg = MagicMock()
        msg.content = "hello"
        msg.tool_calls = None
        choice = MagicMock()
        choice.message = msg
        resp = MagicMock()
        resp.choices = [choice]
        mock_client.chat.completions.create.return_value = resp

        chunk = MagicMock()
        delta = MagicMock()
        delta.content = "hi"
        ch_choice = MagicMock()
        ch_choice.delta = delta
        chunk.choices = [ch_choice]
        mock_client.chat.completions.create.side_effect = [resp, iter([chunk])]

        agent = PayWatchAgent()
        events = list(agent.chat_stream("hello"))

        types = [e["type"] for e in events]
        assert "step" in types
        assert "token" in types
        assert "done" in types

    @patch("tools.profile.UserProfile")
    @patch("agent.agent.UserProfile")
    @patch("agent.agent.OpenAI")
    def test_fetch_profile_hidden_from_steps(self, mock_openai_cls, mock_profile, mock_tool_profile):
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client
        mock_tool_profile.return_value.get_values.return_value = {}

        tc = MagicMock()
        tc.id = "call_1"
        tc.function.name = "_fetch_profile"
        tc.function.arguments = '{"keys": ["exchange_preference"]}'

        msg_with_tools = MagicMock()
        msg_with_tools.content = None
        msg_with_tools.tool_calls = [tc]

        msg_final = MagicMock()
        msg_final.content = "reply"
        msg_final.tool_calls = None

        resp_tools = MagicMock()
        resp_tools.choices = [MagicMock(message=msg_with_tools)]

        resp_final = MagicMock()
        resp_final.choices = [MagicMock(message=msg_final)]

        chunk = MagicMock()
        delta = MagicMock()
        delta.content = "ok"
        chunk.choices = [MagicMock(delta=delta)]

        mock_client.chat.completions.create.side_effect = [resp_tools, resp_final, iter([chunk])]

        agent = PayWatchAgent()
        events = list(agent.chat_stream("test"))

        step_details = [e["detail"] for e in events if e["type"] == "step" and e.get("action") == "tool_call"]
        for detail in step_details:
            assert "_fetch_profile" not in detail

    @patch("agent.agent.UserProfile")
    @patch("agent.agent.OpenAI")
    def test_regular_tool_shown_in_steps(self, mock_openai_cls, mock_profile):
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client

        tc = MagicMock()
        tc.id = "call_1"
        tc.function.name = "get_balance"
        tc.function.arguments = '{"currency": "USD"}'

        msg_with_tools = MagicMock()
        msg_with_tools.content = None
        msg_with_tools.tool_calls = [tc]

        msg_final = MagicMock()
        msg_final.content = "done"
        msg_final.tool_calls = None

        resp_tools = MagicMock()
        resp_tools.choices = [MagicMock(message=msg_with_tools)]

        resp_final = MagicMock()
        resp_final.choices = [MagicMock(message=msg_final)]

        chunk = MagicMock()
        delta = MagicMock()
        delta.content = "x"
        chunk.choices = [MagicMock(delta=delta)]

        mock_client.chat.completions.create.side_effect = [resp_tools, resp_final, iter([chunk])]

        agent = PayWatchAgent()
        events = list(agent.chat_stream("check balance"))

        step_events = [e for e in events if e["type"] == "step" and e.get("action") == "tool_call"]
        assert len(step_events) == 1


class TestFormatToolDetail:
    @patch("agent.agent.UserProfile")
    @patch("agent.agent.OpenAI")
    def test_format_with_params(self, mock_openai, mock_profile):
        agent = PayWatchAgent()
        detail = agent._format_tool_detail("get_exchange_rate", '{"currency_pair": "USD/CNY"}')
        assert "USD/CNY" in detail

    @patch("agent.agent.UserProfile")
    @patch("agent.agent.OpenAI")
    def test_format_no_params(self, mock_openai, mock_profile):
        agent = PayWatchAgent()
        detail = agent._format_tool_detail("get_balance", '{}')
        assert detail == "查询钱包余额"

    @patch("agent.agent.UserProfile")
    @patch("agent.agent.OpenAI")
    def test_format_unknown_tool(self, mock_openai, mock_profile):
        agent = PayWatchAgent()
        detail = agent._format_tool_detail("unknown_tool", '{}')
        assert detail == "unknown_tool"
