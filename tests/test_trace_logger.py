"""TraceLogger 单元测试"""
import json
import os
import time
import tempfile
import pytest

from observability.trace_logger import TraceLogger, TurnContext
from observability.schemas import TurnTrace, LLMCallRecord, ToolCallRecord


class TestTraceSchemas:
    def test_turn_trace_to_dict(self):
        trace = TurnTrace(
            session_id="abc123",
            turn_number=1,
            timestamp="2026-05-08T10:00:00",
            user_input="查余额",
        )
        trace.llm_calls.append(LLMCallRecord(
            model="qwen3.5-plus", input_tokens=100,
            output_tokens=50, latency_ms=1200.5, stream=False,
        ))
        trace.tool_calls.append(ToolCallRecord(
            name="get_balance", action=None,
            arguments={"currency": "USD"},
            result_summary='{"currency":"USD","available":12580.50}',
            latency_ms=5.2, success=True,
        ))
        trace.iteration_count = 1
        trace.final_reply = "你的美元余额是 12,580.50"
        trace.total_latency_ms = 1500.0

        d = trace.to_dict()
        assert d["session_id"] == "abc123"
        assert d["turn_number"] == 1
        assert len(d["llm_calls"]) == 1
        assert d["llm_calls"][0]["input_tokens"] == 100
        assert len(d["tool_calls"]) == 1
        assert d["tool_calls"][0]["name"] == "get_balance"
        assert d["iteration_count"] == 1

    def test_final_reply_truncated(self):
        trace = TurnTrace(
            session_id="x", turn_number=1,
            timestamp="t", user_input="q",
            final_reply="a" * 1000,
        )
        d = trace.to_dict()
        assert len(d["final_reply"]) == 500

    def test_tool_result_truncated(self):
        record = ToolCallRecord(
            name="test", action=None, arguments={},
            result_summary="x" * 500,
            latency_ms=1.0, success=True,
        )
        d = record.to_dict()
        assert len(d["result_summary"]) == 200


class TestTraceLogger:
    def test_creates_log_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TraceLogger(tmpdir)
            ctx = logger.start_turn("测试输入")
            ctx.end_turn("测试回复")
            time.sleep(0.5)
            logger.close()

            files = os.listdir(tmpdir)
            assert len(files) == 1
            assert files[0].startswith("trace_")
            assert files[0].endswith(".jsonl")

            with open(os.path.join(tmpdir, files[0]), "r", encoding="utf-8") as f:
                line = f.readline()
                record = json.loads(line)

            assert record["session_id"] == logger.session_id
            assert record["turn_number"] == 1
            assert record["user_input"] == "测试输入"
            assert record["final_reply"] == "测试回复"
            assert record["total_latency_ms"] >= 0

    def test_multiple_turns(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TraceLogger(tmpdir)
            for i in range(3):
                ctx = logger.start_turn(f"input_{i}")
                ctx.end_turn(f"reply_{i}")
            time.sleep(0.5)
            logger.close()

            files = os.listdir(tmpdir)
            with open(os.path.join(tmpdir, files[0]), "r", encoding="utf-8") as f:
                lines = f.readlines()
            assert len(lines) == 3
            for i, line in enumerate(lines):
                record = json.loads(line)
                assert record["turn_number"] == i + 1

    def test_session_id_consistent(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TraceLogger(tmpdir)
            assert len(logger.session_id) == 12
            ctx1 = logger.start_turn("a")
            ctx1.end_turn("b")
            ctx2 = logger.start_turn("c")
            ctx2.end_turn("d")
            time.sleep(0.5)
            logger.close()

            with open(os.path.join(tmpdir, os.listdir(tmpdir)[0]), "r", encoding="utf-8") as f:
                lines = f.readlines()
            r1 = json.loads(lines[0])
            r2 = json.loads(lines[1])
            assert r1["session_id"] == r2["session_id"]


class TestTurnContext:
    def test_record_llm(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TraceLogger(tmpdir)
            ctx = logger.start_turn("test")

            class FakeResponse:
                model = "qwen3.5-plus"
                class usage:
                    prompt_tokens = 200
                    completion_tokens = 80

            ctx.record_llm(FakeResponse(), 1500.0)
            ctx.end_turn("done")
            time.sleep(0.5)
            logger.close()

            with open(os.path.join(tmpdir, os.listdir(tmpdir)[0]), "r", encoding="utf-8") as f:
                record = json.loads(f.readline())
            assert len(record["llm_calls"]) == 1
            assert record["llm_calls"][0]["input_tokens"] == 200
            assert record["llm_calls"][0]["output_tokens"] == 80
            assert record["iteration_count"] == 1

    def test_record_tool(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            logger = TraceLogger(tmpdir)
            ctx = logger.start_turn("test")
            ctx.record_tool(
                name="get_balance",
                arguments={"currency": "USD"},
                result='{"available": 12580}',
                latency_ms=3.5,
                success=True,
            )
            ctx.end_turn("done")
            time.sleep(0.5)
            logger.close()

            with open(os.path.join(tmpdir, os.listdir(tmpdir)[0]), "r", encoding="utf-8") as f:
                record = json.loads(f.readline())
            assert len(record["tool_calls"]) == 1
            tc = record["tool_calls"][0]
            assert tc["name"] == "get_balance"
            assert tc["arguments"] == {"currency": "USD"}
            assert tc["success"] is True
            assert tc["latency_ms"] == 3.5
