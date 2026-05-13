"""Skill 沉淀单元测试"""
import json
import os
import tempfile
import pytest

from sedimentation.store import SedimentationStore
from sedimentation.miner import sequence_key, extract_intent_pattern, mine_patterns
from sedimentation.evaluator import compute_confidence, update_status, evaluate_skills
from sedimentation.injector import build_skill_hints


class TestStore:
    def setup_method(self):
        self.store = SedimentationStore()

    def test_table_created(self):
        from data.database import get_cursor
        with get_cursor() as cursor:
            cursor.execute("SHOW TABLES LIKE 'sedimented_skills'")
            assert cursor.fetchone() is not None

    def test_upsert_and_get(self):
        skill = {
            "id": "test_skill_001",
            "intent_pattern": "测试",
            "intent_examples": ["测试输入"],
            "tool_sequence": [{"name": "get_balance", "action": None}],
            "confidence": 0.8,
            "observation_count": 10,
            "success_rate": 0.95,
            "avg_latency_ms": 500.0,
            "first_seen": "2026-05-08T10:00:00",
            "last_seen": "2026-05-09T10:00:00",
            "status": "active",
        }
        self.store.upsert_skill(skill)
        details = self.store.get_skill_details(["test_skill_001"])
        assert len(details) == 1
        assert details[0]["id"] == "test_skill_001"
        assert details[0]["confidence"] == 0.8

    def test_upsert_updates_existing(self):
        self.store.upsert_skill({"id": "test_skill_002", "intent_pattern": "", "intent_examples": [], "tool_sequence": [{"name": "a", "action": None}], "confidence": 0.5, "observation_count": 5, "success_rate": 0.9, "avg_latency_ms": 100, "first_seen": "", "last_seen": "", "status": "candidate"})
        self.store.upsert_skill({"id": "test_skill_002", "intent_pattern": "", "intent_examples": [], "tool_sequence": [{"name": "a", "action": None}], "confidence": 0.9, "observation_count": 20, "success_rate": 0.95, "avg_latency_ms": 100, "first_seen": "", "last_seen": "", "status": "active"})
        details = self.store.get_skill_details(["test_skill_002"])
        assert details[0]["confidence"] == 0.9

    def test_get_labels(self):
        self.store.upsert_skill({"id": "test_skill_003", "intent_pattern": "", "intent_examples": ["美元结汇", "换汇建议"], "tool_sequence": [{"name": "a", "action": None}], "confidence": 0.75, "observation_count": 15, "success_rate": 0.9, "avg_latency_ms": 100, "first_seen": "", "last_seen": "", "status": "active"})
        labels = self.store.get_labels()
        found = [l for l in labels if l["id"] == "test_skill_003"]
        assert len(found) == 1
        assert "美元结汇" in found[0]["label"]

    def teardown_method(self):
        from data.database import get_cursor
        with get_cursor() as cursor:
            cursor.execute("DELETE FROM sedimented_skills WHERE id LIKE 'test_skill_%'")


# PLACEHOLDER_TEST_CONTINUED


class TestMiner:
    def test_sequence_key(self):
        tool_calls = [
            {"name": "get_exchange_rate", "action": None},
            {"name": "exchange_strategy", "arguments": {"action": "ma_signal"}},
        ]
        key = sequence_key(tool_calls)
        assert key == "get_exchange_rate -> exchange_strategy:ma_signal"

    def test_sequence_key_no_action(self):
        tool_calls = [
            {"name": "get_balance"},
            {"name": "get_transactions"},
        ]
        key = sequence_key(tool_calls)
        assert key == "get_balance -> get_transactions"

    def test_extract_intent_pattern(self):
        inputs = ["美元该结汇吗", "美元结汇建议", "美元要不要结汇", "现在美元结汇合适吗", "美元结汇时机"]
        pattern, examples = extract_intent_pattern(inputs)
        assert pattern != ""
        assert len(examples) == 2

    def test_mine_patterns_minimum_obs(self):
        traces = []
        for i in range(6):
            traces.append({
                "user_input": f"美元结汇建议{i}",
                "tool_calls": [
                    {"name": "get_exchange_rate", "action": None, "success": True},
                    {"name": "exchange_strategy", "arguments": {"action": "ma_signal"}, "success": True},
                ],
                "total_latency_ms": 1200.0,
                "timestamp": "2026-05-08T10:00:00",
            })
        candidates = mine_patterns(traces, min_obs=5)
        assert len(candidates) == 1
        assert candidates[0]["observation_count"] == 6
        assert candidates[0]["success_rate"] >= 0.8

    def test_mine_patterns_below_threshold(self):
        traces = []
        for i in range(3):
            traces.append({
                "user_input": f"test{i}",
                "tool_calls": [
                    {"name": "a", "success": True},
                    {"name": "b", "success": True},
                ],
                "total_latency_ms": 100,
                "timestamp": "2026-05-08T10:00:00",
            })
        candidates = mine_patterns(traces, min_obs=5)
        assert len(candidates) == 0

    def test_mine_patterns_filters_single_tool(self):
        traces = []
        for i in range(10):
            traces.append({
                "user_input": f"查余额{i}",
                "tool_calls": [{"name": "get_balance", "success": True}],
                "total_latency_ms": 500,
                "timestamp": "2026-05-08T10:00:00",
            })
        candidates = mine_patterns(traces, min_obs=5)
        assert len(candidates) == 0


class TestEvaluator:
    def test_confidence_high(self):
        conf = compute_confidence(20, 0.95, "2026-05-08T10:00:00")
        assert conf > 0.7

    def test_confidence_low_obs(self):
        conf = compute_confidence(2, 0.9, "2026-05-08T10:00:00")
        assert conf < 0.6

    def test_confidence_old(self):
        conf = compute_confidence(20, 0.95, "2026-03-01T10:00:00")
        assert conf < compute_confidence(20, 0.95, "2026-05-08T10:00:00")

    def test_update_status_active(self):
        skill = {"confidence": 0.75}
        assert update_status(skill) == "active"

    def test_update_status_candidate(self):
        skill = {"confidence": 0.5}
        assert update_status(skill) == "candidate"

    def test_update_status_retired(self):
        skill = {"confidence": 0.3}
        assert update_status(skill) == "retired"


class TestInjector:
    def test_empty_skills(self):
        result = build_skill_hints([])
        assert result == ""

    def test_generates_hints(self):
        labels = [
            {"id": "skill_exchange", "label": "美元该结汇吗、现在换汇合适吗", "confidence": 0.85},
        ]
        result = build_skill_hints(labels)
        assert "已沉淀的操作模式" in result
        assert "skill_exchange" in result
        assert "美元该结汇吗" in result
        assert "_fetch_skill" in result

    def test_max_skills_limit(self):
        labels = [
            {"id": f"skill_{i}", "label": f"example_{i}", "confidence": 0.9 - i * 0.1}
            for i in range(5)
        ]
        result = build_skill_hints(labels, max_skills=2)
        assert result.count("skill_") == 2
