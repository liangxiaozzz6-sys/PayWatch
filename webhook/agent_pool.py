"""按用户隔离的 Agent 实例池"""
import time
import threading
import logging

from agent.agent import PayWatchAgent

logger = logging.getLogger(__name__)


class AgentPool:
    def __init__(self, ttl: int = 3600):
        self._agents: dict[str, tuple[PayWatchAgent, float, threading.Lock]] = {}
        self._pool_lock = threading.Lock()
        self._ttl = ttl
        self._start_reaper()

    def get(self, open_id: str) -> tuple[PayWatchAgent, threading.Lock]:
        """获取用户的 Agent 实例和对应的锁"""
        with self._pool_lock:
            if open_id in self._agents:
                agent, _, lock = self._agents[open_id]
                self._agents[open_id] = (agent, time.time(), lock)
                return agent, lock
            agent = PayWatchAgent(open_id=open_id)
            lock = threading.Lock()
            self._agents[open_id] = (agent, time.time(), lock)
            return agent, lock

    def active_count(self) -> int:
        with self._pool_lock:
            return len(self._agents)

    def _start_reaper(self):
        def reap():
            while True:
                time.sleep(300)
                now = time.time()
                with self._pool_lock:
                    expired = [k for k, (_, ts, _) in self._agents.items() if now - ts > self._ttl]
                    for k in expired:
                        agent, _, _ = self._agents.pop(k)
                        self._finalize_agent(agent)
        t = threading.Thread(target=reap, daemon=True)
        t.start()

    def _finalize_agent(self, agent: PayWatchAgent):
        """实例回收时触发画像更新"""
        try:
            messages = agent.conversation.get_messages()
            if messages and agent.conversation.turn_count > 0:
                agent.user_profile.update_from_conversation(messages)
        except Exception:
            logger.exception("Failed to finalize agent")
