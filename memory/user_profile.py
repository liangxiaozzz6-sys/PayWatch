import json
from datetime import datetime
from openai import OpenAI
from config import QWEN_API_KEY, QWEN_BASE_URL, QWEN_MODEL
from data.database import get_cursor


PROFILE_FIELDS = [
    {"key": "exchange_preference", "label": "结汇风格偏好"},
    {"key": "store_scale", "label": "店铺经营规模"},
    {"key": "cash_cycle", "label": "资金周转需求"},
    {"key": "preferred_currencies", "label": "关注的结算币种"},
    {"key": "platforms", "label": "使用的电商平台"},
    {"key": "target_rates", "label": "设定的目标汇率"},
    {"key": "main_category", "label": "主营品类"},
]

PROFILE_EXTRACT_PROMPT = """分析以下对话历史，提取或更新用户画像信息。

当前已有画像：
{current_profiles}

最近的对话内容：
{recent_messages}

对于以下每个画像字段，判断对话中是否有相关的新信息：
- exchange_preference（结汇风格偏好）
- store_scale（店铺经营规模）
- cash_cycle（资金周转需求）
- preferred_currencies（关注的结算币种）
- platforms（使用的电商平台）
- target_rates（设定的目标汇率）
- main_category（主营品类）

规则：
1. 只提取用户明确表达的信息，不要推测
2. 如果已有值且对话中有新信息，融合新旧（不丢失旧内容）
3. 如果新信息与旧信息矛盾，以新为准
4. 如果对话中没有某字段的相关信息，该字段不更新
5. value 要包含具体数值、程度、条件等细节，不要泛泛而谈

输出 JSON（只包含需要更新的字段，无更新则输出空数组）：
{{"updates": [{{"key": "字段名", "new_value": "详细描述", "source": "用户原话片段"}}]}}"""


class UserProfile:
    """用户画像：渐进式披露 + LLM 总结更新"""

    def __init__(self, open_id: str = "__global__"):
        self._open_id = open_id
        self._client = OpenAI(api_key=QWEN_API_KEY, base_url=QWEN_BASE_URL)
        self._ensure_table()

    def _ensure_table(self):
        with get_cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_profile (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    open_id VARCHAR(128) NOT NULL DEFAULT '__global__',
                    key_name VARCHAR(64) NOT NULL,
                    label VARCHAR(32) NOT NULL,
                    value TEXT NOT NULL,
                    source TEXT,
                    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    history JSON,
                    UNIQUE KEY uk_user_key (open_id, key_name)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)

    def get_labels(self) -> list[dict]:
        """返回 key+label 列表，用于注入 system prompt（轻量）"""
        with get_cursor() as cursor:
            cursor.execute("SELECT key_name, label FROM user_profile WHERE open_id = %s", (self._open_id,))
            rows = cursor.fetchall()

        if rows:
            return [{"key": r["key_name"], "label": r["label"]} for r in rows]
        return [{"key": f["key"], "label": f["label"]} for f in PROFILE_FIELDS]

    def get_values(self, keys: list[str]) -> dict[str, str]:
        """根据 key 列表获取详细值，供 _fetch_profile 工具调用"""
        if not keys:
            return {}
        placeholders = ", ".join(["%s"] * len(keys))
        with get_cursor() as cursor:
            cursor.execute(
                f"SELECT key_name, value FROM user_profile WHERE open_id = %s AND key_name IN ({placeholders})",
                [self._open_id] + keys,
            )
            rows = cursor.fetchall()
        return {r["key_name"]: r["value"] for r in rows}

    def get_all_values(self) -> dict[str, str]:
        """获取所有画像的详细值"""
        with get_cursor() as cursor:
            cursor.execute("SELECT key_name, value FROM user_profile WHERE open_id = %s", (self._open_id,))
            rows = cursor.fetchall()
        return {r["key_name"]: r["value"] for r in rows}

    def update_from_conversation(self, messages: list[dict]):
        """用 LLM 从对话历史中提取画像信息并更新数据库"""
        user_messages = [
            m for m in messages
            if m.get("role") in ("user", "assistant") and m.get("content")
        ]
        if not user_messages:
            return

        current = self.get_all_values()
        current_text = "\n".join(
            f"- {k}: {v}" for k, v in current.items()
        ) if current else "（暂无画像数据）"

        recent_text = "\n".join(
            f"{m['role']}: {m['content']}" for m in user_messages[-20:]
        )

        try:
            response = self._client.chat.completions.create(
                model=QWEN_MODEL,
                messages=[{
                    "role": "user",
                    "content": PROFILE_EXTRACT_PROMPT.format(
                        current_profiles=current_text,
                        recent_messages=recent_text,
                    ),
                }],
                temperature=0.3,
                max_tokens=500,
            )
            content = response.choices[0].message.content or ""
            self._apply_updates(content)
        except Exception:
            pass

    def _apply_updates(self, llm_output: str):
        """解析 LLM 输出并写入数据库"""
        try:
            start = llm_output.find("{")
            end = llm_output.rfind("}") + 1
            if start < 0 or end <= 0:
                return
            data = json.loads(llm_output[start:end])
            updates = data.get("updates", [])
        except (json.JSONDecodeError, KeyError):
            return

        if not updates:
            return

        for item in updates:
            key = item.get("key")
            new_value = item.get("new_value")
            source = item.get("source", "")
            if not key or not new_value:
                continue

            label = next(
                (f["label"] for f in PROFILE_FIELDS if f["key"] == key),
                key,
            )
            self._upsert(key, label, new_value, source)

    def _upsert(self, key: str, label: str, new_value: str, source: str):
        """插入或更新画像字段，保留历史版本"""
        with get_cursor() as cursor:
            cursor.execute(
                "SELECT value, source, history FROM user_profile WHERE open_id = %s AND key_name = %s",
                (self._open_id, key),
            )
            existing = cursor.fetchone()

            if existing:
                old_value = existing["value"]
                old_source = existing["source"] or ""
                history = json.loads(existing["history"]) if existing["history"] else []
                history.append({
                    "value": old_value,
                    "source": old_source,
                    "at": datetime.now().strftime("%Y-%m-%d"),
                })
                history = history[-3:]

                cursor.execute(
                    """UPDATE user_profile
                    SET value = %s, source = %s, history = %s, label = %s
                    WHERE open_id = %s AND key_name = %s""",
                    (new_value, source, json.dumps(history, ensure_ascii=False), label, self._open_id, key),
                )
            else:
                cursor.execute(
                    """INSERT INTO user_profile (open_id, key_name, label, value, source, history)
                    VALUES (%s, %s, %s, %s, %s, %s)""",
                    (self._open_id, key, label, new_value, source, "[]"),
                )

    def get_summary(self) -> str:
        """兼容旧接口：返回画像摘要文本"""
        values = self.get_all_values()
        if not values:
            return ""
        labels = {f["key"]: f["label"] for f in PROFILE_FIELDS}
        parts = [f"- {labels.get(k, k)}：{v}" for k, v in values.items()]
        return "\n".join(parts)

    def extract_preferences(self, user_input: str):
        """兼容旧接口：不再做关键词匹配，空操作"""
        pass
