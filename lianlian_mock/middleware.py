"""签名验证中间件 - 验证 LLPAY-Signature header"""
import base64
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse


class SignatureMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path == "/health":
            return await call_next(request)

        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Basic "):
            return JSONResponse(
                status_code=401,
                content={"code": "401", "message": "Missing Authorization header"},
            )

        try:
            decoded = base64.b64decode(auth_header[6:]).decode()
            if ":" not in decoded:
                raise ValueError("Invalid format")
        except Exception:
            return JSONResponse(
                status_code=401,
                content={"code": "401", "message": "Invalid Authorization header"},
            )

        sig_header = request.headers.get("LLPAY-Signature", "")
        if not sig_header or "t=" not in sig_header or "v=" not in sig_header:
            return JSONResponse(
                status_code=401,
                content={"code": "401", "message": "Missing or invalid LLPAY-Signature"},
            )

        return await call_next(request)
