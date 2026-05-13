"""Prompt 构建测试"""
from prompt.system import build_system_prompt


class TestBuildSystemPrompt:
    def test_basic_prompt(self):
        prompt = build_system_prompt()
        assert "PayWatch" in prompt
        assert "跨境电商" in prompt
        assert "当前时间" in prompt

    def test_with_labels(self):
        labels = [
            {"key": "exchange_preference", "label": "结汇风格偏好"},
            {"key": "platforms", "label": "使用的电商平台"},
        ]
        prompt = build_system_prompt(user_profile_labels=labels)
        assert "可用用户画像" in prompt
        assert "exchange_preference" in prompt
        assert "结汇风格偏好" in prompt
        assert "_fetch_profile" in prompt

    def test_without_labels(self):
        prompt = build_system_prompt(user_profile_labels=None)
        assert "可用用户画像" not in prompt

    def test_empty_labels(self):
        prompt = build_system_prompt(user_profile_labels=[])
        assert "可用用户画像" not in prompt

    def test_with_conversation_summary(self):
        prompt = build_system_prompt(conversation_summary="用户之前问了汇率")
        assert "之前的对话摘要" in prompt
        assert "用户之前问了汇率" in prompt

    def test_without_conversation_summary(self):
        prompt = build_system_prompt(conversation_summary="")
        assert "之前的对话摘要" not in prompt

    def test_full_prompt(self):
        labels = [{"key": "store_scale", "label": "店铺规模"}]
        prompt = build_system_prompt(
            user_profile_labels=labels,
            conversation_summary="之前查了余额",
        )
        assert "可用用户画像" in prompt
        assert "store_scale" in prompt
        assert "之前的对话摘要" in prompt
        assert "之前查了余额" in prompt

    def test_prompt_contains_capabilities(self):
        prompt = build_system_prompt()
        assert "查询多平台" in prompt
        assert "实时汇率" in prompt
        assert "异常交易" in prompt

    def test_prompt_contains_behavior_rules(self):
        prompt = build_system_prompt()
        assert "行为准则" in prompt
        assert "输出风格" in prompt
