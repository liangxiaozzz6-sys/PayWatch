"""Trace 数据结构"""
from dataclasses import dataclass, field


@dataclass
class LLMCallRecord:
    model: str
    input_tokens: int
    output_tokens: int
    latency_ms: float
    stream: bool

    def to_dict(self) -> dict:
        return {
            "model": self.model,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "latency_ms": round(self.latency_ms, 1),
            "stream": self.stream,
        }


@dataclass
class ToolCallRecord:
    name: str
    action: str | None
    arguments: dict
    result_summary: str
    latency_ms: float
    success: bool
    error: str | None = None

    def to_dict(self) -> dict:
        d = {
            "name": self.name,
            "action": self.action,
            "arguments": self.arguments,
            "result_summary": self.result_summary[:200],
            "latency_ms": round(self.latency_ms, 1),
            "success": self.success,
        }
        if self.error:
            d["error"] = self.error
        return d


@dataclass
class TurnTrace:
    session_id: str
    turn_number: int
    timestamp: str
    user_input: str
    llm_calls: list[LLMCallRecord] = field(default_factory=list)
    tool_calls: list[ToolCallRecord] = field(default_factory=list)
    iteration_count: int = 0
    final_reply: str = ""
    total_latency_ms: float = 0.0

    def to_dict(self) -> dict:
        return {
            "session_id": self.session_id,
            "turn_number": self.turn_number,
            "timestamp": self.timestamp,
            "user_input": self.user_input,
            "llm_calls": [c.to_dict() for c in self.llm_calls],
            "tool_calls": [c.to_dict() for c in self.tool_calls],
            "iteration_count": self.iteration_count,
            "final_reply": self.final_reply[:500],
            "total_latency_ms": round(self.total_latency_ms, 1),
        }
