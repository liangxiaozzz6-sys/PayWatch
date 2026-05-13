"""语音消息处理：下载音频 + ASR 转文字"""
import io
import json
import logging

import httpx

from config import QWEN_API_KEY, ASR_ENABLED

logger = logging.getLogger(__name__)

DASHSCOPE_ASR_URL = "https://dashscope.aliyuncs.com/api/v1/services/audio/asr/transcription"


async def transcribe_audio(message_id: str, file_key: str, feishu_client) -> str:
    """下载飞书音频并通过 Dashscope ASR 转文字"""
    if not ASR_ENABLED:
        logger.warning("ASR disabled, skipping audio message")
        return ""

    try:
        audio_data = feishu_client.download_resource(message_id, file_key, "audio")
        if not audio_data:
            return ""

        text = await _call_dashscope_asr(audio_data)
        return text
    except Exception:
        logger.exception("Failed to transcribe audio")
        return ""


async def _call_dashscope_asr(audio_data: bytes) -> str:
    """调用阿里云 Dashscope 语音识别"""
    import base64
    audio_b64 = base64.b64encode(audio_data).decode()

    headers = {
        "Authorization": f"Bearer {QWEN_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "paraformer-realtime-v2",
        "input": {
            "audio": audio_b64,
            "format": "opus",
            "sample_rate": 16000,
        },
        "parameters": {
            "language_hints": ["zh"],
        },
    }

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(DASHSCOPE_ASR_URL, json=payload, headers=headers)
        data = resp.json()

    output = data.get("output", {})
    results = output.get("results", [])
    if results:
        return results[0].get("text", "")

    sentence = output.get("sentence", {})
    if sentence:
        return sentence.get("text", "")

    return ""
