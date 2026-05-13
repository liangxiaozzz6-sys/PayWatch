import os

QWEN_API_KEY = os.getenv("QWEN_API_KEY", "")
QWEN_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
QWEN_MODEL = "qwen3.5-plus"

MEMORY_DIR = os.path.join(os.path.dirname(__file__), "memory", "storage")
CONVERSATION_MAX_TURNS = 20

RATE_API_URL = "https://open.er-api.com/v6/latest"
RATE_CACHE_TTL = 1800  # 30 minutes

# 数据源: "mysql" / "mock" / "lianlian"
DATA_PROVIDER = os.getenv("DATA_PROVIDER", "lianlian")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_DATABASE", "paywatch"),
    "charset": "utf8mb4",
}

# 连连支付 API 配置
_BASE_DIR = os.path.dirname(__file__)
LIANLIAN_BASE_URL = os.getenv("LIANLIAN_BASE_URL", "http://localhost:8222/gateway/v2")
LIANLIAN_CLIENT_ID = os.getenv("LIANLIAN_CLIENT_ID", "mock_client_id")
LIANLIAN_CLIENT_SECRET = os.getenv("LIANLIAN_CLIENT_SECRET", "mock_client_secret")
LIANLIAN_PRIVATE_KEY_PATH = os.getenv(
    "LIANLIAN_PRIVATE_KEY_PATH", os.path.join(_BASE_DIR, "keys", "merchant_private.pem")
)
LIANLIAN_PUBLIC_KEY_PATH = os.getenv(
    "LIANLIAN_PUBLIC_KEY_PATH", os.path.join(_BASE_DIR, "keys", "merchant_public.pem")
)
LIANLIAN_TIMEOUT = int(os.getenv("LIANLIAN_TIMEOUT", "30"))
LIANLIAN_MAX_RETRIES = int(os.getenv("LIANLIAN_MAX_RETRIES", "3"))

# 可观测性
LOG_ENABLED = os.getenv("LOG_ENABLED", "false").lower() == "true"
LOG_DIR = os.getenv("LOG_DIR", os.path.join(_BASE_DIR, "logs"))

# Skill 沉淀
SEDIMENTATION_ENABLED = os.getenv("SEDIMENTATION_ENABLED", "true").lower() == "true"
SEDIMENTATION_MIN_OBSERVATIONS = int(os.getenv("SEDIMENTATION_MIN_OBS", "5"))
SEDIMENTATION_CONFIDENCE_THRESHOLD = float(os.getenv("SEDIMENTATION_CONFIDENCE", "0.6"))
SEDIMENTATION_MAX_PROMPT_SKILLS = int(os.getenv("SEDIMENTATION_MAX_SKILLS", "3"))

# 飞书机器人
FEISHU_APP_ID = os.getenv("FEISHU_APP_ID", "")
FEISHU_APP_SECRET = os.getenv("FEISHU_APP_SECRET", "")
FEISHU_VERIFICATION_TOKEN = os.getenv("FEISHU_VERIFICATION_TOKEN", "")
FEISHU_ENCRYPT_KEY = os.getenv("FEISHU_ENCRYPT_KEY", "")
FEISHU_BOT_NAME = os.getenv("FEISHU_BOT_NAME", "PayWatch")
FEISHU_AGENT_TTL = int(os.getenv("FEISHU_AGENT_TTL", "3600"))
FEISHU_WEBHOOK_PORT = int(os.getenv("FEISHU_WEBHOOK_PORT", "8333"))

# 语音识别（使用 Dashscope，和 Qwen 共用 API Key）
ASR_ENABLED = os.getenv("ASR_ENABLED", "true").lower() == "true"

