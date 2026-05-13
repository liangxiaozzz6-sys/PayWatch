"""飞书机器人启动入口"""
import uvicorn

from config import FEISHU_WEBHOOK_PORT
from webhook.feishu_server import app  # noqa: F401

if __name__ == "__main__":
    uvicorn.run("webhook.feishu_server:app", host="0.0.0.0", port=FEISHU_WEBHOOK_PORT, reload=False)
