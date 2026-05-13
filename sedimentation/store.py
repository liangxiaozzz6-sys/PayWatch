"""沉淀 Skill 持久化存储（MySQL + 渐进式披露）"""
import json
from datetime import datetime

from data.database import get_cursor


class SedimentationStore:
    """Skill 沉淀存储：MySQL 持久化，支持渐进式披露"""

    def __init__(self):
        self._ensure_table()

    def _ensure_table(self):
        with get_cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sedimented_skills (
                    id VARCHAR(64) PRIMARY KEY,
                    intent_pattern VARCHAR(256) NOT NULL DEFAULT '',
                    intent_examples JSON,
                    tool_sequence JSON NOT NULL,
                    confidence FLOAT NOT NULL DEFAULT 0,
                    observation_count INT NOT NULL DEFAULT 0,
                    success_rate FLOAT NOT NULL DEFAULT 0,
                    avg_latency_ms FLOAT NOT NULL DEFAULT 0,
                    first_seen DATETIME,
                    last_seen DATETIME,
                    status ENUM('candidate', 'active', 'retired') NOT NULL DEFAULT 'candidate',
                    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)

    def get_labels(self) -> list[dict]:
        """返回 active skills 的轻量标签，用于注入 system prompt"""
        with get_cursor() as cursor:
            cursor.execute(
                "SELECT id, intent_examples, confidence FROM sedimented_skills WHERE status = 'active' ORDER BY confidence DESC"
            )
            rows = cursor.fetchall()
        labels = []
        for row in rows:
            examples = json.loads(row["intent_examples"]) if row["intent_examples"] else []
            label = "、".join(examples[:2]) if examples else row["id"]
            labels.append({"id": row["id"], "label": label, "confidence": row["confidence"]})
        return labels

    def get_skill_details(self, skill_ids: list[str]) -> list[dict]:
        """根据 id 列表获取完整 skill 信息，供 _fetch_skill 工具调用"""
        if not skill_ids:
            return []
        placeholders = ", ".join(["%s"] * len(skill_ids))
        with get_cursor() as cursor:
            cursor.execute(
                f"SELECT id, intent_pattern, intent_examples, tool_sequence, confidence, observation_count, success_rate FROM sedimented_skills WHERE id IN ({placeholders})",
                skill_ids,
            )
            rows = cursor.fetchall()
        results = []
        for row in rows:
            results.append({
                "id": row["id"],
                "intent_pattern": row["intent_pattern"],
                "intent_examples": json.loads(row["intent_examples"]) if row["intent_examples"] else [],
                "tool_sequence": json.loads(row["tool_sequence"]) if row["tool_sequence"] else [],
                "confidence": row["confidence"],
                "observation_count": row["observation_count"],
                "success_rate": row["success_rate"],
            })
        return results

    def get_active_skills(self) -> list[dict]:
        """获取所有 active skills 的完整信息"""
        with get_cursor() as cursor:
            cursor.execute(
                "SELECT * FROM sedimented_skills WHERE status = 'active' ORDER BY confidence DESC"
            )
            rows = cursor.fetchall()
        return [self._row_to_dict(r) for r in rows]

    def get_all_skills(self) -> list[dict]:
        """获取所有 skills"""
        with get_cursor() as cursor:
            cursor.execute("SELECT * FROM sedimented_skills ORDER BY confidence DESC")
            rows = cursor.fetchall()
        return [self._row_to_dict(r) for r in rows]

    def upsert_skill(self, skill: dict):
        """插入或更新 skill"""
        with get_cursor() as cursor:
            cursor.execute(
                """INSERT INTO sedimented_skills
                    (id, intent_pattern, intent_examples, tool_sequence, confidence,
                     observation_count, success_rate, avg_latency_ms, first_seen, last_seen, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    intent_pattern = VALUES(intent_pattern),
                    intent_examples = VALUES(intent_examples),
                    tool_sequence = VALUES(tool_sequence),
                    confidence = VALUES(confidence),
                    observation_count = VALUES(observation_count),
                    success_rate = VALUES(success_rate),
                    avg_latency_ms = VALUES(avg_latency_ms),
                    last_seen = VALUES(last_seen),
                    status = VALUES(status)""",
                (
                    skill["id"],
                    skill.get("intent_pattern", ""),
                    json.dumps(skill.get("intent_examples", []), ensure_ascii=False),
                    json.dumps(skill.get("tool_sequence", []), ensure_ascii=False),
                    skill.get("confidence", 0),
                    skill.get("observation_count", 0),
                    skill.get("success_rate", 0),
                    skill.get("avg_latency_ms", 0),
                    skill.get("first_seen") or None,
                    skill.get("last_seen") or None,
                    skill.get("status", "candidate"),
                ),
            )

    def bulk_save(self, skills: list[dict]):
        """批量保存 skills"""
        for skill in skills:
            self.upsert_skill(skill)

    def _row_to_dict(self, row: dict) -> dict:
        return {
            "id": row["id"],
            "intent_pattern": row["intent_pattern"],
            "intent_examples": json.loads(row["intent_examples"]) if row["intent_examples"] else [],
            "tool_sequence": json.loads(row["tool_sequence"]) if row["tool_sequence"] else [],
            "confidence": row["confidence"],
            "observation_count": row["observation_count"],
            "success_rate": row["success_rate"],
            "avg_latency_ms": row["avg_latency_ms"],
            "first_seen": row["first_seen"].isoformat() if row.get("first_seen") else "",
            "last_seen": row["last_seen"].isoformat() if row.get("last_seen") else "",
            "status": row["status"],
        }
