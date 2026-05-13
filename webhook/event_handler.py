"""飞书事件去重"""
import time
import threading


class EventDedup:
    def __init__(self, ttl: int = 300):
        self._seen: dict[str, float] = {}
        self._ttl = ttl
        self._lock = threading.Lock()

    def is_duplicate(self, event_id: str) -> bool:
        now = time.time()
        with self._lock:
            expired = [k for k, ts in self._seen.items() if now - ts > self._ttl]
            for k in expired:
                del self._seen[k]
            if event_id in self._seen:
                return True
            self._seen[event_id] = now
            return False
