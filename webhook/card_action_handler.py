"""卡片按钮点击回调处理"""
import json
import logging

from tools.base import get_tool
from webhook.pending_ops import pending_ops
from webhook.feishu_client import FeishuClient
from webhook.feishu_card import build_final_card, build_error_card
from prompt.card_text import (
    CARD_FOOTER, ACTION_CANCELLED_TITLE, ACTION_CANCELLED_MSG,
    ACTION_EXPIRED, ACTION_FORBIDDEN, ACTION_TOOL_NOT_FOUND,
)

logger = logging.getLogger(__name__)

_STATUS_MAP = {
    "APPLYING": "申请中",
    "ACTIVE": "已激活",
    "CANCELLED": "已注销",
    "FROZEN": "已冻结",
    "SUCCESS": "成功",
    "PENDING": "处理中",
    "PROCESSING": "处理中",
    "FAILED": "失败",
}


def _fmt_time(val: str) -> str:
    if not val or "T" not in str(val):
        return str(val)
    return str(val).replace("T", " ").split(".")[0].rstrip("Z")


def _fmt_amount(currency: str, amount) -> str:
    try:
        return f"{currency} {float(amount):,.2f}"
    except (ValueError, TypeError):
        return f"{currency} {amount}"


def _format_withdraw(data: dict) -> str:
    """格式化提现结果"""
    lines = ["✅ 提现已提交", ""]
    lines.append(f"**提现金额**: {_fmt_amount(data.get('withdraw_currency', 'USD'), data.get('withdraw_amount', '0'))}")

    conversion = data.get("conversion", {})
    if conversion:
        lines.append(f"**汇率**: {conversion.get('rate', '-')}")
        lines.append(f"**到账金额**: {_fmt_amount(conversion.get('buy_currency', 'CNY'), conversion.get('buy_amount', '-'))}")

    fee = data.get("fee", {})
    if fee and fee.get("amount") and fee["amount"] != "0.00":
        lines.append(f"**手续费**: {_fmt_amount(fee.get('currency', 'USD'), fee['amount'])}")

    lines.append(f"**收款账户**: {data.get('beneficiary_id', '-')}")
    lines.append(f"**状态**: {_STATUS_MAP.get(data.get('status', ''), data.get('status', '-'))}")
    lines.append(f"**请求ID**: {data.get('request_id', '-')}")
    return "\n".join(lines)


def _format_payout(data: dict) -> str:
    """格式化付款结果"""
    lines = ["✅ 付款已提交", ""]
    lines.append(f"**付款金额**: {_fmt_amount(data.get('source_currency', 'USD'), data.get('source_amount', '0'))}")

    if data.get("target_currency") != data.get("source_currency"):
        lines.append(f"**到账金额**: {_fmt_amount(data.get('target_currency', ''), data.get('target_amount', ''))}")

    conversion = data.get("conversion", {})
    if conversion and conversion.get("rate"):
        lines.append(f"**汇率**: {conversion['rate']}")

    fee = data.get("fee", {})
    if fee and fee.get("amount") and fee["amount"] != "0.00":
        lines.append(f"**手续费**: {_fmt_amount(fee.get('currency', 'USD'), fee['amount'])}")

    lines.append(f"**收款人**: {data.get('payee_id', '-')}")
    lines.append(f"**用途**: {data.get('purpose', '-')}")
    lines.append(f"**状态**: {_STATUS_MAP.get(data.get('status', ''), data.get('status', '-'))}")
    lines.append(f"**请求ID**: {data.get('request_id', '-')}")
    return "\n".join(lines)


def _format_lock_fx(data: dict) -> str:
    """格式化锁汇结果"""
    lines = ["✅ 锁汇成功", ""]
    lines.append(f"**汇率**: {data.get('rate', '-')}")
    lines.append(f"**方向**: {data.get('sell_currency', '')} → {data.get('buy_currency', '')}")
    lines.append(f"**有效期**: {data.get('validity', '-')}")
    if data.get("valid_ending_before"):
        lines.append(f"**过期时间**: {_fmt_time(data['valid_ending_before'])}")
    lines.append(f"**锁汇ID**: {data.get('rate_id', '-')}")
    return "\n".join(lines)


def _format_card(data: dict) -> str:
    """格式化虚拟卡操作结果"""
    status = data.get("status", "")
    if status == "CANCELLED":
        title = "✅ 虚拟卡已注销"
    else:
        title = "✅ 虚拟卡申请已提交"

    lines = [title, ""]
    lines.append(f"**卡片名称**: {data.get('card_name', '-')}")
    lines.append(f"**卡片ID**: {data.get('card_id', '-')}")
    lines.append(f"**币种**: {data.get('currency', '-')}")
    lines.append(f"**单笔限额**: {data.get('per_transaction_limit', '-')}")
    lines.append(f"**状态**: {_STATUS_MAP.get(status, status)}")
    if data.get("create_time"):
        lines.append(f"**创建时间**: {_fmt_time(data['create_time'])}")
    return "\n".join(lines)


def _format_refund(data: dict) -> str:
    """格式化退款结果"""
    lines = ["✅ 退款已提交", ""]
    lines.append(f"**退款金额**: {_fmt_amount(data.get('send_currency', data.get('pay_currency', 'USD')), data.get('send_amount', data.get('pay_amount', '0')))}")

    fee = data.get("fee", {})
    if fee and fee.get("amount") and fee["amount"] != "0.00":
        lines.append(f"**手续费**: {_fmt_amount(fee.get('currency', 'USD'), fee['amount'])}")

    lines.append(f"**原支付单号**: {data.get('request_payment_id', '-')}")
    lines.append(f"**状态**: {_STATUS_MAP.get(data.get('status', ''), data.get('status', '-'))}")
    lines.append(f"**请求ID**: {data.get('request_id', '-')}")
    return "\n".join(lines)


def _format_result(tool_name: str, raw_result: str) -> str:
    """将工具返回的 JSON 格式化为可读文案"""
    try:
        data = json.loads(raw_result)
    except (json.JSONDecodeError, TypeError):
        return raw_result

    if isinstance(data, dict) and "error" in data:
        return f"⚠️ {data['error']}"

    if not isinstance(data, dict):
        return raw_result

    if "withdraw" in tool_name:
        return _format_withdraw(data)
    if "payout" in tool_name:
        if data.get("rate_id") and not data.get("source_amount"):
            return _format_lock_fx(data)
        return _format_payout(data)
    if "card" in tool_name:
        return _format_card(data)
    if "payment" in tool_name:
        return _format_refund(data)

    return _format_lock_fx(data) if "rate_id" in data else raw_result


def handle_card_action(action_value: str, open_id: str, feishu: FeishuClient) -> str | None:
    """处理按钮点击，返回要更新的卡片内容（或 None）"""
    try:
        data = json.loads(action_value)
        # 处理双重 JSON 编码：飞书可能返回 '"{\\"action\\"...}"'
        if isinstance(data, str):
            data = json.loads(data)
    except (json.JSONDecodeError, TypeError):
        return None

    action = data.get("action")
    op_id = data.get("op_id")

    if not op_id:
        return None

    if action == "cancel":
        pending_ops.remove(op_id)
        return json.dumps({
            "config": {"wide_screen_mode": True},
            "header": {"title": {"tag": "plain_text", "content": ACTION_CANCELLED_TITLE}, "template": "grey"},
            "elements": [
                {"tag": "div", "text": {"tag": "lark_md", "content": ACTION_CANCELLED_MSG}},
                {"tag": "hr"},
                {"tag": "note", "elements": [{"tag": "plain_text", "content": CARD_FOOTER.format(bot_name="PayWatch")}]},
            ],
        }, ensure_ascii=False)

    if action == "confirm":
        op = pending_ops.get(op_id)
        if not op:
            return build_error_card(ACTION_EXPIRED)

        if op["open_id"] != open_id:
            return build_error_card(ACTION_FORBIDDEN)

        pending_ops.remove(op_id)

        tool = get_tool(op["tool_name"])
        if not tool:
            return build_error_card(ACTION_TOOL_NOT_FOUND.format(tool_name=op["tool_name"]))

        try:
            result = tool.execute(**op["arguments"])
            formatted = _format_result(op["tool_name"], result)
            return build_final_card([], formatted)
        except Exception as e:
            logger.exception("Tool execution failed: %s", op["tool_name"])
            return build_error_card(str(e))

    return None
