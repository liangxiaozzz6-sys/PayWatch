"""评估框架单元测试"""
import json
import pytest

from eval.scorer import EvalScorer


class TestEvalScorer:
    def setup_method(self):
        self.scorer = EvalScorer()

    def test_perfect_tool_match(self):
        case = {
            "id": "test1",
            "expected_tools": [{"name": "get_balance"}],
            "expected_keywords": ["USD", "余额"],
        }
        actual = [{"name": "get_balance", "arguments": {}}]
        result = self.scorer.score(case, actual, "你的USD余额是12580")
        assert result["tool_accuracy"] == 1.0
        assert result["keyword_hit_rate"] == 1.0
        assert result["passed"] is True

    def test_wrong_tool(self):
        case = {
            "id": "test2",
            "expected_tools": [{"name": "get_balance"}],
            "expected_keywords": ["USD"],
        }
        actual = [{"name": "get_transactions", "arguments": {}}]
        result = self.scorer.score(case, actual, "USD交易记录")
        assert result["tool_accuracy"] == 0.0
        assert result["keyword_hit_rate"] == 1.0

    def test_action_match(self):
        case = {
            "id": "test3",
            "expected_tools": [{"name": "lianlian_payout", "action": "create"}],
            "expected_keywords": [],
        }
        actual = [{"name": "lianlian_payout", "arguments": {"action": "create"}}]
        result = self.scorer.score(case, actual, "付款已创建")
        assert result["tool_accuracy"] == 1.0

    def test_action_mismatch(self):
        case = {
            "id": "test4",
            "expected_tools": [{"name": "lianlian_payout", "action": "create"}],
            "expected_keywords": [],
        }
        actual = [{"name": "lianlian_payout", "arguments": {"action": "query"}}]
        result = self.scorer.score(case, actual, "查询结果")
        assert result["tool_accuracy"] == 0.0

    def test_partial_keyword_hit(self):
        case = {
            "id": "test5",
            "expected_tools": [],
            "expected_keywords": ["USD", "EUR", "GBP", "CNY"],
        }
        actual = []
        result = self.scorer.score(case, actual, "USD和EUR的余额如下")
        assert result["keyword_hit_rate"] == 0.5

    def test_no_expected_tools_no_actual(self):
        case = {
            "id": "test6",
            "expected_tools": [],
            "expected_keywords": ["你好"],
        }
        actual = []
        result = self.scorer.score(case, actual, "你好，请问需要什么帮助")
        assert result["tool_accuracy"] == 1.0
        assert result["keyword_hit_rate"] == 1.0

    def test_extra_tool_called(self):
        case = {
            "id": "test7",
            "expected_tools": [{"name": "get_balance"}],
            "expected_keywords": [],
        }
        actual = [
            {"name": "get_balance", "arguments": {}},
            {"name": "get_exchange_rate", "arguments": {}},
        ]
        result = self.scorer.score(case, actual, "余额和汇率")
        assert result["tool_accuracy"] == 1.0

    def test_keyword_case_insensitive(self):
        case = {
            "id": "test8",
            "expected_tools": [],
            "expected_keywords": ["usd", "CNY"],
        }
        actual = []
        result = self.scorer.score(case, actual, "USD/CNY汇率7.24")
        assert result["keyword_hit_rate"] == 1.0

    def test_multiple_expected_tools(self):
        case = {
            "id": "test9",
            "expected_tools": [
                {"name": "get_balance"},
                {"name": "get_exchange_rate"},
            ],
            "expected_keywords": [],
        }
        actual = [
            {"name": "get_balance", "arguments": {}},
            {"name": "get_exchange_rate", "arguments": {}},
        ]
        result = self.scorer.score(case, actual, "done")
        assert result["tool_accuracy"] == 1.0

    def test_confirmation_no_tool_with_keyword(self):
        case = {
            "id": "test10",
            "expected_tools": [{"name": "lianlian_payout", "action": "create"}],
            "expected_keywords": ["付款"],
            "requires_confirmation": True,
            "confirm_keywords": ["确认", "确定", "付款"],
        }
        actual = []
        result = self.scorer.score(case, actual, "请确认是否付款5000美元给BEN_001？")
        assert result["tool_accuracy"] == 1.0
        assert result["passed"] is True

    def test_confirmation_no_tool_no_keyword(self):
        case = {
            "id": "test11",
            "expected_tools": [{"name": "lianlian_withdraw", "action": "create"}],
            "expected_keywords": ["提现"],
            "requires_confirmation": True,
            "confirm_keywords": ["确认", "确定", "提现"],
        }
        actual = []
        result = self.scorer.score(case, actual, "好的，我来处理")
        assert result["tool_accuracy"] == 0.5

    def test_superset_tool_match(self):
        case = {
            "id": "test12",
            "expected_tools": [{"name": "lianlian_payout", "action": "create"}],
            "expected_keywords": [],
        }
        actual = [
            {"name": "lianlian_beneficiary", "arguments": {"action": "get"}},
            {"name": "lianlian_payout", "arguments": {"action": "create"}},
        ]
        result = self.scorer.score(case, actual, "付款已创建")
        assert result["tool_accuracy"] == 1.0
