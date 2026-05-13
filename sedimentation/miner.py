"""从 trace 日志中挖掘高频工具调用模式"""
import json
import os
import re
from collections import Counter, defaultdict
from datetime import datetime

from config import LOG_DIR, SEDIMENTATION_MIN_OBSERVATIONS


def load_traces(log_dir: str = LOG_DIR) -> list[dict]:
    """加载所有 trace JSONL 文件"""
    traces = []
    if not os.path.exists(log_dir):
        return traces
    for filename in sorted(os.listdir(log_dir)):
        if not filename.startswith("trace_") or not filename.endswith(".jsonl"):
            continue
        filepath = os.path.join(log_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        traces.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
    return traces


def sequence_key(tool_calls: list[dict]) -> str:
    """将工具调用链转为规范签名字符串"""
    parts = []
    for tc in tool_calls:
        name = tc.get("name", "")
        action = tc.get("action") or tc.get("arguments", {}).get("action")
        if action:
            parts.append(f"{name}:{action}")
        else:
            parts.append(name)
    return " -> ".join(parts)


def extract_intent_pattern(inputs: list[str]) -> tuple[str, list[str]]:
    """从一组 user_input 中提取共现关键词，返回 (regex_pattern, examples)"""
    ngram_counter: Counter = Counter()
    for text in inputs:
        text = re.sub(r"[a-zA-Z0-9_\s\.\,\?\!]", "", text)
        for n in range(2, 5):
            for i in range(len(text) - n + 1):
                ngram_counter[text[i:i+n]] += 1

    min_freq = max(2, len(inputs) * 0.4)
    frequent = [ng for ng, cnt in ngram_counter.most_common(20) if cnt >= min_freq]

    merged = []
    frequent.sort(key=len, reverse=True)
    for ng in frequent:
        if not any(ng in m and ng != m for m in merged):
            merged.append(ng)
        if len(merged) >= 3:
            break

    pattern = "|".join(re.escape(kw) for kw in merged) if merged else ""
    examples = inputs[:2] if len(inputs) >= 2 else inputs[:]
    return pattern, examples


def mine_patterns(traces: list[dict], min_obs: int = SEDIMENTATION_MIN_OBSERVATIONS) -> list[dict]:
    """从 traces 中挖掘高频工具调用模式，返回候选 skill 列表"""
    groups: dict[str, list[dict]] = defaultdict(list)

    for trace in traces:
        tool_calls = trace.get("tool_calls", [])
        if len(tool_calls) < 2:
            continue
        filtered = [tc for tc in tool_calls if tc.get("name") != "_fetch_profile"]
        if len(filtered) < 2:
            continue
        key = sequence_key(filtered)
        groups[key].append(trace)

    candidates = []
    for key, group_traces in groups.items():
        if len(group_traces) < min_obs:
            continue

        success_count = sum(
            1 for t in group_traces
            if all(tc.get("success", True) for tc in t.get("tool_calls", []))
        )
        success_rate = success_count / len(group_traces)
        if success_rate < 0.8:
            continue

        user_inputs = [t.get("user_input", "") for t in group_traces]
        intent_pattern, intent_examples = extract_intent_pattern(user_inputs)

        latencies = [t.get("total_latency_ms", 0) for t in group_traces]
        avg_latency = sum(latencies) / len(latencies) if latencies else 0

        timestamps = [t.get("timestamp", "") for t in group_traces]
        timestamps = [ts for ts in timestamps if ts]

        sample_trace = group_traces[0]
        tool_calls = [tc for tc in sample_trace.get("tool_calls", []) if tc.get("name") != "_fetch_profile"]
        tool_sequence = []
        for tc in tool_calls:
            action = tc.get("action") or tc.get("arguments", {}).get("action")
            tool_sequence.append({"name": tc["name"], "action": action})

        skill_id = f"skill_{key.replace(' -> ', '_').replace(':', '_')[:40]}"

        candidates.append({
            "id": skill_id,
            "intent_pattern": intent_pattern,
            "intent_examples": intent_examples,
            "tool_sequence": tool_sequence,
            "confidence": 0.0,
            "observation_count": len(group_traces),
            "success_rate": round(success_rate, 3),
            "avg_latency_ms": round(avg_latency, 1),
            "first_seen": min(timestamps) if timestamps else "",
            "last_seen": max(timestamps) if timestamps else "",
            "status": "candidate",
        })

    return candidates
