"""带确认按钮的卡片"""
import json

from prompt.card_text import (
    CARD_FOOTER_TTL, CONFIRM_WITHDRAW_TITLE, CONFIRM_PAYOUT_TITLE,
    CONFIRM_LOCK_FX_TITLE, CONFIRM_CARD_APPLY_TITLE, CONFIRM_CARD_CANCEL_TITLE,
    CONFIRM_REFUND_TITLE, CONFIRM_DEFAULT_TITLE, CONFIRM_BTN_OK, CONFIRM_BTN_CANCEL,
    CONFIRM_DEFAULT_UNKNOWN,
)


def _format_amount(amount) -> str:
    try:
        return f"{float(amount):,.2f}"
    except (ValueError, TypeError):
        return str(amount)


def _build_details(action_type: str, params: dict) -> tuple[str, list[str]]:
    """根据操作类型提取标题和详情行"""
    if action_type == "withdraw":
        currency = params.get("withdraw_currency", params.get("currency", "USD"))
        amount = params.get("withdraw_amount", params.get("amount", "0"))
        account = params.get("beneficiary_id", params.get("account_name", CONFIRM_DEFAULT_UNKNOWN))
        return CONFIRM_WITHDRAW_TITLE, [
            f"**金额**: {currency} {_format_amount(amount)}",
            f"**收款账户**: {account}",
        ]

    if action_type == "payout":
        currency = params.get("source_currency", params.get("currency", "USD"))
        amount = params.get("source_amount", params.get("amount", "0"))
        payee = params.get("payee_id", params.get("beneficiary_name", CONFIRM_DEFAULT_UNKNOWN))
        return CONFIRM_PAYOUT_TITLE, [
            f"**金额**: {currency} {_format_amount(amount)}",
            f"**收款人**: {payee}",
        ]

    if action_type == "lock_fx":
        sell = params.get("sell_currency", "USD")
        buy = params.get("buy_currency", "CNY")
        return CONFIRM_LOCK_FX_TITLE, [
            f"**卖出币种**: {sell}",
            f"**买入币种**: {buy}",
        ]

    if action_type == "card_apply":
        name = params.get("card_name", CONFIRM_DEFAULT_UNKNOWN)
        currency = params.get("currency", "USD")
        limit_val = params.get("per_transaction_limit", CONFIRM_DEFAULT_UNKNOWN)
        return CONFIRM_CARD_APPLY_TITLE, [
            f"**卡片名称**: {name}",
            f"**币种**: {currency}",
            f"**单笔限额**: {limit_val}",
        ]

    if action_type == "card_cancel":
        card_id = params.get("card_id", CONFIRM_DEFAULT_UNKNOWN)
        return CONFIRM_CARD_CANCEL_TITLE, [
            f"**卡片ID**: {card_id}",
        ]

    if action_type == "refund":
        amount = params.get("refund_amount", params.get("amount", "0"))
        currency = params.get("currency", "USD")
        payment_id = params.get("payment_id", CONFIRM_DEFAULT_UNKNOWN)
        return CONFIRM_REFUND_TITLE, [
            f"**退款金额**: {currency} {_format_amount(amount)}",
            f"**原支付单号**: {payment_id}",
        ]

    return CONFIRM_DEFAULT_TITLE, [f"**{k}**: {v}" for k, v in params.items() if k != "action"]


def build_confirmation_card(op_id: str, action_type: str, params: dict, bot_name: str = "PayWatch") -> str:
    """构建需要用户确认的操作卡片"""
    title, details = _build_details(action_type, params)
    content = "\n".join(details)

    card = {
        "config": {
            "wide_screen_mode": True,
            "enable_forward": False,
        },
        "header": {
            "title": {"tag": "plain_text", "content": title},
            "template": "orange",
        },
        "elements": [
            {
                "tag": "div",
                "text": {"tag": "lark_md", "content": content},
            },
            {"tag": "hr"},
            {
                "tag": "action",
                "actions": [
                    {
                        "tag": "button",
                        "text": {"tag": "plain_text", "content": CONFIRM_BTN_OK},
                        "type": "primary",
                        "value": json.dumps({"action": "confirm", "op_id": op_id}),
                    },
                    {
                        "tag": "button",
                        "text": {"tag": "plain_text", "content": CONFIRM_BTN_CANCEL},
                        "type": "danger",
                        "value": json.dumps({"action": "cancel", "op_id": op_id}),
                    },
                ],
            },
            {"tag": "hr"},
            {
                "tag": "note",
                "elements": [{"tag": "plain_text", "content": CARD_FOOTER_TTL.format(bot_name=bot_name)}],
            },
        ],
    }
    return json.dumps(card, ensure_ascii=False)
