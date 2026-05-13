"""订阅表 CRUD"""
import json
from data.database import get_cursor


def _ensure_table():
    with get_cursor() as cursor:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_subscription (
                id INT AUTO_INCREMENT PRIMARY KEY,
                open_id VARCHAR(128) NOT NULL,
                sub_type VARCHAR(64) NOT NULL,
                config JSON NOT NULL,
                enabled TINYINT(1) NOT NULL DEFAULT 1,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_sub_type (sub_type, enabled),
                INDEX idx_open_id (open_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)


_ensure_table()


def add_subscription(open_id: str, sub_type: str, config: dict) -> int:
    with get_cursor() as cursor:
        cursor.execute(
            "INSERT INTO user_subscription (open_id, sub_type, config) VALUES (%s, %s, %s)",
            (open_id, sub_type, json.dumps(config, ensure_ascii=False)),
        )
        return cursor.lastrowid


def remove_subscription(open_id: str, sub_type: str, config_match: dict | None = None) -> int:
    if config_match:
        with get_cursor() as cursor:
            cursor.execute(
                "SELECT id, config FROM user_subscription WHERE open_id = %s AND sub_type = %s AND enabled = 1",
                (open_id, sub_type),
            )
            rows = cursor.fetchall()
            deleted = 0
            for row in rows:
                row_config = json.loads(row["config"]) if isinstance(row["config"], str) else row["config"]
                if all(row_config.get(k) == v for k, v in config_match.items()):
                    cursor.execute("UPDATE user_subscription SET enabled = 0 WHERE id = %s", (row["id"],))
                    deleted += 1
            return deleted
    else:
        with get_cursor() as cursor:
            cursor.execute(
                "UPDATE user_subscription SET enabled = 0 WHERE open_id = %s AND sub_type = %s AND enabled = 1",
                (open_id, sub_type),
            )
            return cursor.rowcount


def list_subscriptions(open_id: str) -> list[dict]:
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT id, sub_type, config, created_at FROM user_subscription WHERE open_id = %s AND enabled = 1",
            (open_id,),
        )
        rows = cursor.fetchall()
    result = []
    for r in rows:
        cfg = json.loads(r["config"]) if isinstance(r["config"], str) else r["config"]
        result.append({"id": r["id"], "sub_type": r["sub_type"], "config": cfg, "created_at": str(r["created_at"])})
    return result


def get_active_subscriptions(sub_type: str) -> list[dict]:
    with get_cursor() as cursor:
        cursor.execute(
            "SELECT open_id, config FROM user_subscription WHERE sub_type = %s AND enabled = 1",
            (sub_type,),
        )
        rows = cursor.fetchall()
    result = []
    for r in rows:
        cfg = json.loads(r["config"]) if isinstance(r["config"], str) else r["config"]
        result.append({"open_id": r["open_id"], "config": cfg})
    return result
