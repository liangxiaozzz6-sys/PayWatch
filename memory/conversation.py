from config import CONVERSATION_MAX_TURNS
from memory.summarizer import ConversationSummarizer


class ConversationMemory:
    """短期记忆：管理对话历史，带滑动窗口和自动摘要"""

    def __init__(self, max_turns: int = CONVERSATION_MAX_TURNS):
        self.max_turns = max_turns
        self._messages: list[dict] = []
        self._summarizer = ConversationSummarizer()
        self._profile_update_callback = None
        self._global_turn_count = 0

    def set_profile_update_callback(self, callback):
        """注册画像更新回调，在摘要触发时同步调用"""
        self._profile_update_callback = callback

    def add_message(self, message: dict):
        self._messages.append(message)
        if message.get("role") == "user":
            self._global_turn_count += 1
        self._auto_summarize()

    def get_messages(self) -> list[dict]:
        return list(self._messages)

    def get_summary(self) -> str:
        return self._summarizer.get_summary()

    def _auto_summarize(self):
        """当对话超过阈值时自动触发摘要 + 画像更新"""
        if self._summarizer.should_summarize(self._messages, threshold=10):
            if self._profile_update_callback:
                self._profile_update_callback(self._messages)
            summary, kept = self._summarizer.summarize(self._messages, keep_recent=4)
            self._messages = kept

    def clear(self):
        self._messages.clear()
        self._summarizer.clear()

    @property
    def turn_count(self) -> int:
        return sum(1 for m in self._messages if m["role"] == "user")
