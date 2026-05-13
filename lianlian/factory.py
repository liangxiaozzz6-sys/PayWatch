"""LianLianClient 单例工厂"""
from lianlian import LianLianClient, LianLianSigner
from config import (
    LIANLIAN_BASE_URL,
    LIANLIAN_CLIENT_ID,
    LIANLIAN_CLIENT_SECRET,
    LIANLIAN_PRIVATE_KEY_PATH,
    LIANLIAN_PUBLIC_KEY_PATH,
    LIANLIAN_TIMEOUT,
    LIANLIAN_MAX_RETRIES,
)

_client: LianLianClient | None = None


class _MockSigner:
    """Mock 环境下的假签名器，生成格式正确但不做真实签名"""

    def build_signature_header(self, body: str = "") -> str:
        import time
        return f"t={int(time.time())}&v=mock_signature"


def get_lianlian_client() -> LianLianClient:
    global _client
    if _client is None:
        if "localhost" in LIANLIAN_BASE_URL or "lianlian-mock" in LIANLIAN_BASE_URL:
            signer = _MockSigner()
        else:
            signer = LianLianSigner(LIANLIAN_PRIVATE_KEY_PATH, LIANLIAN_PUBLIC_KEY_PATH)
        _client = LianLianClient(
            base_url=LIANLIAN_BASE_URL,
            client_id=LIANLIAN_CLIENT_ID,
            client_secret=LIANLIAN_CLIENT_SECRET,
            signer=signer,
            max_retries=LIANLIAN_MAX_RETRIES,
            timeout=LIANLIAN_TIMEOUT,
        )
    return _client
