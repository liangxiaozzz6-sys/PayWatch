import json
from openai import OpenAI
from config import QWEN_API_KEY, QWEN_BASE_URL, QWEN_MODEL, MEMORY_DIR
from memory.store import MemoryStore


SUMMARIZE_PROMPT = """请将以下对话历史压缩为一段简洁的摘要（不超过200字）。
保留关键信息：用户问了什么、得到了什么结论、涉及哪些金额和币种。

对话历史：
{conversation}

输出格式：直接输出摘要文本，不要加标题或前缀。"""


class ConversationSummarizer:
    """对话摘要器：当对话过长时压缩早期内容为摘要"""

    def __init__(self):
        self._store = MemoryStore("conversation_summary")
        self._client = OpenAI(api_key=QWEN_API_KEY, base_url=QWEN_BASE_URL)

    def get_summary(self) -> str:
        data = self._store.load()
        return data.get("summary", "")

    def should_summarize(self, messages: list[dict], threshold: int = 10) -> bool:
        user_count = sum(1 for m in messages if m.get("role") == "user")
        return user_count >= threshold

    def summarize(self, messages: list[dict], keep_recent: int = 4) -> tuple[str, list[dict]]:
        """
        压缩对话历史。
        返回 (摘要文本, 保留的最近消息列表)
        """
        user_assistant = [
            m for m in messages if m.get("role") in ("user", "assistant") and m.get("content")
        ]

        to_summarize = user_assistant[:-keep_recent]
        to_keep = messages[-self._count_recent_messages(messages, keep_recent):]

        if not to_summarize:
            return "", messages

        conversation_text = "\n".join(
            f"{m['role']}: {m['content']}" for m in to_summarize
        )

        try:
            response = self._client.chat.completions.create(
                model=QWEN_MODEL,
                messages=[
                    {"role": "user", "content": SUMMARIZE_PROMPT.format(conversation=conversation_text)}
                ],
                temperature=0.3,
                max_tokens=300,
            )
            summary = response.choices[0].message.content or ""
        except Exception:
            summary = self._fallback_summarize(to_summarize)

        existing = self.get_summary()
        if existing:
            combined = f"{existing}\n---\n{summary}"
        else:
            combined = summary

        self._store.save({"summary": combined})
        return combined, to_keep

    def _count_recent_messages(self, messages: list[dict], keep_turns: int) -> int:
        """计算保留最近 N 轮对话需要的消息数"""
        count = 0
        turns = 0
        for m in reversed(messages):
            count += 1
            if m.get("role") == "user":
                turns += 1
                if turns >= keep_turns:
                    break
        return count

    def _fallback_summarize(self, messages: list[dict]) -> str:
        """LLM 不可用时的简单摘要"""
        topics = set()
        for m in messages:
            content = m.get("content", "")
            if "余额" in content or "balance" in content.lower():
                topics.add("余额查询")
            if "汇率" in content or "结汇" in content:
                topics.add("汇率/结汇")
            if "到账" in content or "收款" in content:
                topics.add("到账记录")
            if "异常" in content or "告警" in content:
                topics.add("异常检测")
        return f"用户之前咨询了：{'、'.join(topics) if topics else '多个收款相关问题'}"

    def clear(self):
        self._store.save({"summary": ""})
