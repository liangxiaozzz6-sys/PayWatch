"""Agent 决策日志：JSONL trace logger with async file writing."""
import json
import os
import queue
import threading
import time
import uuid
from datetime import datetime

from observability.schemas import TurnTrace, LLMCallRecord, ToolCallRecord


class TraceLogger:
    def __init__(self, log_dir: str):
        self._log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        self._session_id = uuid.uuid4().hex[:12]
        self._turn_counter = 0
        self._queue: queue.Queue = queue.Queue()
        self._stop_event = threading.Event()
        self._writer = threading.Thread(target=self._writer_loop, daemon=True)
        self._writer.start()

    @property
    def session_id(self) -> str:
        return self._session_id

    def start_turn(self, user_input: str) -> "TurnContext":
        self._turn_counter += 1
        trace = TurnTrace(
            session_id=self._session_id,
            turn_number=self._turn_counter,
            timestamp=datetime.now().isoformat(),
            user_input=user_input,
        )
        return TurnContext(trace, self)

    def _enqueue(self, trace: TurnTrace):
        self._queue.put(trace.to_dict())

    def _writer_loop(self):
        while not self._stop_event.is_set():
            try:
                record = self._queue.get(timeout=1.0)
                self._write_record(record)
            except queue.Empty:
                continue

    def _write_record(self, record: dict):
        date_str = datetime.now().strftime("%Y-%m-%d")
        path = os.path.join(self._log_dir, f"trace_{date_str}.jsonl")
        line = json.dumps(record, ensure_ascii=False)
        with open(path, "a", encoding="utf-8") as f:
            f.write(line + "\n")

    def close(self):
        self._stop_event.set()
        while not self._queue.empty():
            try:
                record = self._queue.get_nowait()
                self._write_record(record)
            except queue.Empty:
                break


class TurnContext:
    """收集单轮对话的 trace 数据，结束时自动 flush。"""

    def __init__(self, trace: TurnTrace, logger: TraceLogger):
        self._trace = trace
        self._logger = logger
        self._start_time = time.time()

    def record_llm(self, response, latency_ms: float, stream: bool = False):
        usage = getattr(response, "usage", None)
        input_tokens = getattr(usage, "prompt_tokens", 0) or 0 if usage else 0
        output_tokens = getattr(usage, "completion_tokens", 0) or 0 if usage else 0
        model = getattr(response, "model", "") or ""
        self._trace.llm_calls.append(LLMCallRecord(
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_ms=latency_ms,
            stream=stream,
        ))
        self._trace.iteration_count += 1

    def record_tool(self, name: str, arguments: dict, result: str, latency_ms: float, success: bool, error: str | None = None):
        action = arguments.get("action") if isinstance(arguments, dict) else None
        self._trace.tool_calls.append(ToolCallRecord(
            name=name,
            action=action,
            arguments=arguments,
            result_summary=result[:200] if result else "",
            latency_ms=latency_ms,
            success=success,
            error=error,
        ))

    def end_turn(self, final_reply: str):
        self._trace.final_reply = final_reply
        self._trace.total_latency_ms = (time.time() - self._start_time) * 1000
        self._logger._enqueue(self._trace)
