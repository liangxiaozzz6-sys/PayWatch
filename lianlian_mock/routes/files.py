"""文件上传/下载接口"""
import uuid
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

router = APIRouter(tags=["Files"])


@router.post("/api/v1/files/upload")
async def upload_file(request: Request):
    return {"id": f"FILE_{uuid.uuid4().hex[:12].upper()}"}


@router.post("/api/v1/files/download")
async def download_file(request: Request):
    return JSONResponse(content=None, status_code=200)


@router.post("/api/v1/reports/download/token")
async def download_report_token(request: Request):
    return JSONResponse(content=None, status_code=200)
