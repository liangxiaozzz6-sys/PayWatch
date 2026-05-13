"""待确认操作存储"""
import time
import threading
import uuid


class PendingOps:
    def __init__(self, ttl: int = 300):
        self._ops: dict[str, dict] = {}
        self._lock = threading.Lock()
        self._ttl = ttl
        self._start_reaper()

    def create(self, open_id: str, tool_name: str, arguments: dict) -> str:
        op_id = uuid.uuid4().hex[:12]
        with self._lock:
            self._ops[op_id] = {
                "open_id": open_id,
                "tool_name": tool_name,
                "arguments": arguments,
                "created_at": time.time(),
            }
        return op_id

    def get(self, op_id: str) -> dict | None:
        with self._lock:
            op = self._ops.get(op_id)
            if op and time.time() - op["created_at"] < self._ttl:
                return op
            return None

    def remove(self, op_id: str):
        with self._lock:
            self._ops.pop(op_id, None)

    def _start_reaper(self):
        def reap():
            while True:
                time.sleep(60)
                now = time.time()
                with self._lock:
                    expired = [k for k, v in self._ops.items() if now - v["created_at"] > self._ttl]
                    for k in expired:
                        del self._ops[k]
        t = threading.Thread(target=reap, daemon=True)
        t.start()


pending_ops = PendingOps()
