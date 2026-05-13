"""飞书 Webhook 单元测试"""
import json
from unittest.mock import patch, MagicMock

import pytest
from fastapi.testclient import TestClient

from webhook.feishu_server import app
from webhook.feishu_card import build_card, build_error_card, build_progress_card, build_final_card
from webhook.crypto import decrypt_event, verify_signature
from webhook.event_handler import EventDedup


client = TestClient(app)


class TestChallenge:
    def test_url_verification(self):
        resp = client.post("/webhook/feishu", json={"challenge": "test_token_123"})
        assert resp.status_code == 200
        assert resp.json()["challenge"] == "test_token_123"


class TestEventDedup:
    def test_first_event_not_duplicate(self):
        d = EventDedup()
        assert d.is_duplicate("evt_001") is False

    def test_second_event_is_duplicate(self):
        d = EventDedup()
        d.is_duplicate("evt_002")
        assert d.is_duplicate("evt_002") is True


class TestCard:
    def test_build_card_with_steps_and_reply(self):
        events = [
            {"type": "step", "step": 1, "action": "tool_call", "detail": "查询钱包余额"},
            {"type": "step", "step": 2, "action": "tool_call", "detail": "查询实时汇率(USD/CNY)"},
            {"type": "done", "full_reply": "你的余额是 $1000"},
        ]
        card_json = build_card(events)
        card = json.loads(card_json)
        assert card["header"]["template"] == "blue"
        assert "处理步骤" in card["elements"][0]["text"]["content"]
        assert "你的余额是 $1000" in card["elements"][2]["text"]["content"]

    def test_build_card_no_steps(self):
        events = [{"type": "done", "full_reply": "直接回复"}]
        card_json = build_card(events)
        card = json.loads(card_json)
        assert card["elements"][0]["text"]["content"] == "直接回复"

    def test_build_error_card(self):
        card_json = build_error_card("timeout")
        card = json.loads(card_json)
        assert card["header"]["template"] == "red"
        assert "timeout" in card["elements"][0]["text"]["content"]

    def test_progress_card_initial(self):
        card_json = build_progress_card([], current_action="正在理解你的问题")
        card = json.loads(card_json)
        assert "⏳" in card["elements"][0]["text"]["content"]

    def test_progress_card_with_steps(self):
        card_json = build_progress_card(["查询余额", "查询汇率"], current_action="正在生成回复")
        card = json.loads(card_json)
        content = card["elements"][0]["text"]["content"]
        assert "✓ 查询余额" in content
        assert "✓ 查询汇率" in content
        assert "⏳ 正在生成回复" in content

    def test_final_card(self):
        card_json = build_final_card(["查询余额"], "余额 $1000")
        card = json.loads(card_json)
        assert "✓ 查询余额" in card["elements"][0]["text"]["content"]
        assert "余额 $1000" in card["elements"][2]["text"]["content"]


class TestCrypto:
    def test_verify_signature_valid(self):
        ts = "1234567890"
        nonce = "abc"
        key = "secret"
        body = '{"test": true}'
        import hashlib
        content = ts + nonce + key + body
        sig = hashlib.sha256(content.encode()).hexdigest()
        assert verify_signature(ts, nonce, key, body, sig) is True

    def test_verify_signature_invalid(self):
        assert verify_signature("ts", "nonce", "key", "body", "wrong") is False


class TestWebhook:
    @patch("webhook.feishu_server.FEISHU_VERIFICATION_TOKEN", "test_token")
    def test_invalid_token_rejected(self):
        payload = {
            "header": {"token": "bad_token", "event_id": "e1", "event_type": "im.message.receive_v1"},
            "event": {},
        }
        resp = client.post("/webhook/feishu", json=payload)
        assert resp.status_code == 403

    def test_non_text_message_ignored(self):
        payload = {
            "header": {"token": "", "event_id": "e2", "event_type": "im.message.receive_v1"},
            "event": {"message": {"message_type": "image", "chat_type": "p2p"}},
        }
        resp = client.post("/webhook/feishu", json=payload)
        assert resp.status_code == 200
        assert resp.json()["msg"] == "only text/audio supported"
