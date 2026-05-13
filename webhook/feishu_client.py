"""飞书 API 客户端：token 管理 + 消息发送"""
import json
import time

import httpx


class FeishuClient:
    BASE_URL = "https://open.feishu.cn/open-apis"

    def __init__(self, app_id: str, app_secret: str):
        self._app_id = app_id
        self._app_secret = app_secret
        self._token: str = ""
        self._token_expires_at: float = 0
        self._http = httpx.Client(timeout=10)

    @property
    def token(self) -> str:
        if time.time() >= self._token_expires_at:
            self._refresh_token()
        return self._token

    def _refresh_token(self):
        resp = self._http.post(
            f"{self.BASE_URL}/auth/v3/tenant_access_token/internal",
            json={"app_id": self._app_id, "app_secret": self._app_secret},
        )
        data = resp.json()
        self._token = data.get("tenant_access_token", "")
        self._token_expires_at = time.time() + data.get("expire", 7200) - 300

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}

    def send_card(self, receive_id: str, card_content: str, msg_id: str | None = None) -> str:
        """发送或回复卡片消息，返回消息 ID"""
        if msg_id:
            url = f"{self.BASE_URL}/im/v1/messages/{msg_id}/reply"
            body = {"msg_type": "interactive", "content": card_content}
        else:
            url = f"{self.BASE_URL}/im/v1/messages?receive_id_type=open_id"
            body = {"receive_id": receive_id, "msg_type": "interactive", "content": card_content}
        resp = self._http.post(url, json=body, headers=self._headers())
        data = resp.json()
        return data.get("data", {}).get("message_id", "")

    def update_card(self, message_id: str, card_content: str):
        """更新已发送的卡片消息"""
        url = f"{self.BASE_URL}/im/v1/messages/{message_id}"
        body = {"msg_type": "interactive", "content": card_content}
        return self._http.patch(url, json=body, headers=self._headers())

    def send_text(self, receive_id: str, text: str, msg_id: str | None = None):
        """降级发送纯文本"""
        content = json.dumps({"text": text})
        if msg_id:
            url = f"{self.BASE_URL}/im/v1/messages/{msg_id}/reply"
            body = {"msg_type": "text", "content": content}
        else:
            url = f"{self.BASE_URL}/im/v1/messages?receive_id_type=open_id"
            body = {"receive_id": receive_id, "msg_type": "text", "content": content}
        return self._http.post(url, json=body, headers=self._headers())

    def download_resource(self, message_id: str, file_key: str, resource_type: str = "audio") -> bytes:
        """下载消息中的资源文件（音频、图片等）"""
        url = f"{self.BASE_URL}/im/v1/messages/{message_id}/resources/{file_key}?type={resource_type}"
        headers = {"Authorization": f"Bearer {self.token}"}
        resp = self._http.get(url, headers=headers)
        return resp.content
