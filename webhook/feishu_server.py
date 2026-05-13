"""飞书 Webhook 服务：接收事件 + 异步处理"""
import asyncio
import json
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from config import (
    FEISHU_APP_ID,
    FEISHU_APP_SECRET,
    FEISHU_VERIFICATION_TOKEN,
    FEISHU_ENCRYPT_KEY,
    FEISHU_BOT_NAME,
    FEISHU_AGENT_TTL,
)
from webhook.crypto import decrypt_event, verify_signature
from webhook.event_handler import EventDedup
from webhook.agent_pool import AgentPool
from webhook.feishu_client import FeishuClient
from webhook.feishu_card import build_progress_card, build_final_card, build_error_card
from webhook.card_action_handler import handle_card_action
from webhook.pending_ops import pending_ops
from webhook.action_card import build_confirmation_card
from scheduler.engine import start_scheduler, stop_scheduler
from prompt.card_text import TOAST_PROCESSING, PROGRESS_GENERATING
from prompt.messages import STEP_THINKING

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app):
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(title="PayWatch Feishu Bot", lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "ok"}


dedup = EventDedup(ttl=300)
pool = AgentPool(ttl=FEISHU_AGENT_TTL)
feishu = FeishuClient(app_id=FEISHU_APP_ID, app_secret=FEISHU_APP_SECRET)


@app.post("/webhook/feishu")
async def webhook(request: Request):
    raw_body = await request.body()
    body_str = raw_body.decode("utf-8")
    data = json.loads(body_str)

    if FEISHU_ENCRYPT_KEY and "encrypt" in data:
        data = decrypt_event(data["encrypt"], FEISHU_ENCRYPT_KEY)

    if "challenge" in data:
        return JSONResponse({"challenge": data["challenge"]})

    header = data.get("header", {})
    token = header.get("token", "")
    if FEISHU_VERIFICATION_TOKEN and token != FEISHU_VERIFICATION_TOKEN:
        return JSONResponse({"code": 403, "msg": "invalid token"}, status_code=403)

    event_id = header.get("event_id", "")
    if event_id and dedup.is_duplicate(event_id):
        return JSONResponse({"code": 0, "msg": "duplicate"})

    event_type = header.get("event_type", "")

    if event_type == "card.action.trigger":
        event = data.get("event", {})
        action = event.get("action", {})
        action_value = action.get("value", "")
        operator = event.get("operator", {})
        open_id = operator.get("open_id", "")
        message_id = event.get("context", {}).get("open_message_id", "")
        logger.info(f"Card action event: open_id={open_id}, value={action_value}, msg_id={message_id}")

        if not action_value or not open_id:
            return JSONResponse({"code": 0, "msg": "ok"})

        if isinstance(action_value, dict):
            action_value = json.dumps(action_value)

        try:
            card_content = handle_card_action(action_value, open_id, feishu)
            if card_content and message_id:
                feishu.update_card(message_id, card_content)
        except Exception as e:
            logger.exception("Card action handler error")

        return JSONResponse({"code": 0, "msg": "ok"})

    if event_type != "im.message.receive_v1":
        return JSONResponse({"code": 0, "msg": "ignored"})

    event = data.get("event", {})
    message = event.get("message", {})
    msg_type = message.get("message_type", "")
    if msg_type not in ("text", "audio"):
        return JSONResponse({"code": 0, "msg": "only text/audio supported"})

    sender = event.get("sender", {}).get("sender_id", {})
    open_id = sender.get("open_id", "")
    msg_id = message.get("message_id", "")
    chat_type = message.get("chat_type", "")

    content = json.loads(message.get("content", "{}"))

    if msg_type == "audio":
        from webhook.audio_handler import transcribe_audio
        file_key = content.get("file_key", "")
        msg_id_for_audio = message.get("message_id", "")
        if not file_key:
            return JSONResponse({"code": 0, "msg": "no audio file_key"})
        text = await transcribe_audio(msg_id_for_audio, file_key, feishu)
        if not text:
            return JSONResponse({"code": 0, "msg": "transcription failed"})
    else:
        text = content.get("text", "").strip()

    if chat_type == "group":
        mentions = message.get("mentions", [])
        if not mentions:
            return JSONResponse({"code": 0, "msg": "not mentioned"})
        for m in mentions:
            at_text = m.get("key", "")
            text = text.replace(at_text, "").strip()

    if not text:
        return JSONResponse({"code": 0, "msg": "empty"})

    asyncio.create_task(_process_message(open_id, text, msg_id))
    return JSONResponse({"code": 0, "msg": "ok"})


def _resolve_action_type(tool_name: str, action: str) -> str:
    """根据工具名和 action 确定确认卡片类型"""
    if "withdraw" in tool_name:
        return "withdraw"
    if "payout" in tool_name:
        if action == "lock_fx":
            return "lock_fx"
        return "payout"
    if "card" in tool_name:
        if action == "cancel":
            return "card_cancel"
        return "card_apply"
    if "payment" in tool_name:
        return "refund"
    return "default"


async def _process_message(open_id: str, text: str, msg_id: str):
    try:
        card = build_progress_card([], current_action=STEP_THINKING, bot_name=FEISHU_BOT_NAME)
        sent_msg_id = feishu.send_card(receive_id=open_id, card_content=card, msg_id=msg_id)

        agent, lock = pool.get(open_id)

        def on_step(steps: list[str], current: str):
            card = build_progress_card(steps, current_action=current, bot_name=FEISHU_BOT_NAME)
            feishu.update_card(sent_msg_id, card)

        result = await asyncio.get_event_loop().run_in_executor(
            None, lambda: _run_agent_progressive(agent, lock, text, on_step, open_id)
        )
        steps, reply_text, confirmation_info = result

        if confirmation_info:
            op_id = pending_ops.create(
                open_id=confirmation_info["open_id"],
                tool_name=confirmation_info["tool_name"],
                arguments=confirmation_info["arguments"],
            )
            action_type = _resolve_action_type(
                confirmation_info["tool_name"],
                confirmation_info["arguments"].get("action", ""),
            )
            confirm_card = build_confirmation_card(
                op_id=op_id,
                action_type=action_type,
                params=confirmation_info["arguments"],
            )
            feishu.update_card(sent_msg_id, confirm_card)
        else:
            final_card = build_final_card(steps, reply_text, bot_name=FEISHU_BOT_NAME)
            feishu.update_card(sent_msg_id, final_card)
    except Exception as e:
        logger.exception("Error processing message for %s", open_id)
        error_card = build_error_card(str(e), bot_name=FEISHU_BOT_NAME)
        try:
            if sent_msg_id:
                feishu.update_card(sent_msg_id, error_card)
            else:
                feishu.send_card(receive_id=open_id, card_content=error_card, msg_id=msg_id)
        except Exception:
            logger.exception("Failed to send error card")


def _run_agent_progressive(agent, lock, text: str, on_step, open_id: str) -> tuple[list[str], str, dict | None]:
    """返回 (steps, reply_text, confirmation_info)"""
    with lock:
        steps = []
        reply_text = ""
        confirmation_info = None
        for event in agent.chat_stream(text):
            ev_type = event.get("type")
            if ev_type == "step" and event.get("action") == "tool_call":
                steps.append(event.get("detail", ""))
                on_step(steps, "")
            elif ev_type == "step" and event.get("action") == "generating":
                on_step(steps, PROGRESS_GENERATING)
            elif ev_type == "confirmation_required":
                confirmation_info = {
                    "tool_name": event["tool_name"],
                    "arguments": event["arguments"],
                    "open_id": open_id,
                }
            elif ev_type == "done":
                reply_text = event.get("full_reply", "")
        return steps, reply_text, confirmation_info


@app.post("/webhook/feishu/card_action")
async def card_action(request: Request):
    """飞书卡片按钮点击回调"""
    raw_body = await request.body()
    body_str = raw_body.decode("utf-8")
    logger.info("[CARD_ACTION] raw: %s", body_str[:500])

    try:
        data = json.loads(body_str)
    except json.JSONDecodeError:
        return JSONResponse({})

    if FEISHU_ENCRYPT_KEY and "encrypt" in data:
        data = decrypt_event(data["encrypt"], FEISHU_ENCRYPT_KEY)

    if "challenge" in data:
        return JSONResponse({"challenge": data["challenge"]})

    if data.get("type") == "url_verification":
        return JSONResponse({"challenge": data.get("challenge", "")})

    event = data.get("event", {})
    if event:
        action = event.get("action", {})
        action_value = action.get("value", "")
        open_id = event.get("operator", {}).get("open_id", "")
        message_id = event.get("context", {}).get("open_message_id", "")
    else:
        action = data.get("action", {})
        action_value = action.get("value", "")
        open_id = data.get("open_id", "")
        message_id = data.get("open_message_id", "")

    if not action_value or not open_id:
        return JSONResponse({})

    if isinstance(action_value, dict):
        action_value = json.dumps(action_value)

    try:
        card_content = handle_card_action(action_value, open_id, feishu)
        if card_content:
            card_json = json.loads(card_content)
            return JSONResponse({
                "card": {
                    "type": "raw",
                    "data": card_json,
                }
            })
    except Exception as e:
        logger.exception("[CARD_ACTION] error")

    return JSONResponse({})
