"""OAuth2.0 Token 接口"""
from fastapi import APIRouter

router = APIRouter(tags=["OAuth2.0"])


@router.get("/llg-oauth2/token")
def get_access_token():
    return {
        "access_token": "mock_access_token_abc123def456",
        "refresh_token": "mock_refresh_token_xyz789",
        "expires_in": 7200,
    }
