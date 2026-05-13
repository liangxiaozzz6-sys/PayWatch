"""连连支付 HTTP 客户端

认证方式：
- Authorization: Basic <Base64(client_id:client_secret)>
- LLPAY-Signature: t=<epoch>&v=<RSA-SHA256签名>
"""
import base64
import json
import time
from typing import Any

import httpx

from lianlian.signer import LianLianSigner
from lianlian.errors import (
    LianLianAPIError,
    LianLianTimeoutError,
    LianLianRetryExhaustedError,
)


class LianLianClient:
    def __init__(
        self,
        base_url: str,
        client_id: str,
        client_secret: str,
        signer: LianLianSigner,
        max_retries: int = 3,
        timeout: int = 30,
    ):
        self._base_url = base_url.rstrip("/")
        self._client_id = client_id
        self._client_secret = client_secret
        self._signer = signer
        self._max_retries = max_retries
        self._timeout = timeout
        self._http = httpx.Client(base_url=self._base_url, timeout=self._timeout)

    def _build_basic_token(self) -> str:
        credentials = f"{self._client_id}:{self._client_secret}"
        return base64.b64encode(credentials.encode()).decode()

    def _build_headers(self, body: str = "") -> dict[str, str]:
        return {
            "Content-Type": "application/json",
            "Authorization": f"Basic {self._build_basic_token()}",
            "LLPAY-Signature": self._signer.build_signature_header(body),
        }

    def request(
        self, method: str, path: str, body: dict[str, Any] | None = None
    ) -> Any:
        body_str = json.dumps(body, ensure_ascii=False) if body else ""
        headers = self._build_headers(body_str)

        last_error: Exception | None = None
        for attempt in range(self._max_retries):
            try:
                if method.upper() == "GET":
                    resp = self._http.get(path, headers=headers, params=body)
                elif method.upper() == "DELETE":
                    resp = self._http.delete(path, headers=headers)
                else:
                    resp = self._http.post(path, headers=headers, content=body_str)

                if resp.status_code == 429:
                    time.sleep(2 ** (attempt + 1))
                    continue

                if resp.status_code >= 500:
                    last_error = LianLianAPIError(
                        str(resp.status_code), "Server Error"
                    )
                    time.sleep(2**attempt)
                    continue

                if resp.status_code >= 400:
                    try:
                        err_data = resp.json()
                        raise LianLianAPIError(
                            err_data.get("code", str(resp.status_code)),
                            err_data.get("message", resp.text),
                            err_data.get("trace_id", ""),
                        )
                    except (json.JSONDecodeError, KeyError):
                        raise LianLianAPIError(str(resp.status_code), resp.text)

                if resp.status_code == 204 or not resp.content:
                    return None

                return resp.json()

            except httpx.TimeoutException:
                last_error = LianLianTimeoutError(
                    f"Request timeout after {self._timeout}s"
                )
                if attempt < self._max_retries - 1:
                    time.sleep(2**attempt)
                continue

        raise LianLianRetryExhaustedError(
            f"Failed after {self._max_retries} attempts: {last_error}"
        )

    def get(self, path: str, params: dict | None = None) -> Any:
        return self.request("GET", path, params)

    def post(self, path: str, body: dict | None = None) -> Any:
        return self.request("POST", path, body)

    def delete(self, path: str) -> Any:
        return self.request("DELETE", path)

    def close(self):
        self._http.close()
