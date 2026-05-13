import json
import os
from config import MEMORY_DIR


class MemoryStore:
    """记忆持久化，使用 JSON 文件存储"""

    def __init__(self, namespace: str):
        self._namespace = namespace
        self._dir = MEMORY_DIR
        os.makedirs(self._dir, exist_ok=True)
        self._filepath = os.path.join(self._dir, f"{namespace}.json")

    def load(self) -> dict:
        if os.path.exists(self._filepath):
            with open(self._filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def save(self, data: dict):
        with open(self._filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def delete(self):
        if os.path.exists(self._filepath):
            os.remove(self._filepath)
