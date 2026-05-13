"""连连支付 RSA 签名工具

签名格式：LLPAY-Signature: t=<unix_timestamp>&v=<RSA-SHA256-Signature>
签名内容：{timestamp}.{request_body}（GET 无 body 时为 {timestamp}.）
"""
import base64
import time
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

from lianlian.errors import LianLianError


class LianLianSigner:
    def __init__(self, private_key_path: str, public_key_path: str):
        self._private_key_path = private_key_path
        self._public_key_path = public_key_path
        self._private_key = None
        self._public_key = None

    def _ensure_keys_loaded(self):
        if self._private_key is None:
            try:
                self._private_key = self._load_private_key(self._private_key_path)
                self._public_key = self._load_public_key(self._public_key_path)
            except FileNotFoundError as e:
                raise LianLianError(f"签名密钥文件不存在: {e.filename}，请检查 keys/ 目录配置") from e

    @staticmethod
    def _load_private_key(path: str):
        pem_data = Path(path).read_bytes()
        return serialization.load_pem_private_key(pem_data, password=None)

    @staticmethod
    def _load_public_key(path: str):
        pem_data = Path(path).read_bytes()
        return serialization.load_pem_public_key(pem_data)

    def sign(self, payload: str) -> str:
        self._ensure_keys_loaded()
        signature = self._private_key.sign(
            payload.encode("utf-8"),
            padding.PKCS1v15(),
            hashes.SHA256(),
        )
        return base64.b64encode(signature).decode("utf-8")

    def verify(self, payload: str, signature: str) -> bool:
        self._ensure_keys_loaded()
        try:
            sig_bytes = base64.b64decode(signature)
            self._public_key.verify(
                sig_bytes,
                payload.encode("utf-8"),
                padding.PKCS1v15(),
                hashes.SHA256(),
            )
            return True
        except Exception:
            return False

    def build_signature_header(self, body: str = "") -> str:
        """构建 LLPAY-Signature header 值"""
        t = str(int(time.time()))
        sign_content = f"{t}.{body}"
        v = self.sign(sign_content)
        return f"t={t}&v={v}"

    @staticmethod
    def parse_signature_header(header: str) -> tuple[str, str]:
        """解析 LLPAY-Signature header，返回 (timestamp, signature)"""
        parts = {}
        for item in header.split("&"):
            if "=" in item:
                key, value = item.split("=", 1)
                parts[key] = value
        return parts.get("t", ""), parts.get("v", "")

    def verify_request(self, header: str, body: str = "") -> bool:
        """验证请求签名"""
        t, v = self.parse_signature_header(header)
        if not t or not v:
            return False
        sign_content = f"{t}.{body}"
        return self.verify(sign_content, v)
