"""通知卡片模板"""
import json

from prompt.card_text import (
    CARD_FOOTER, ALERT_RATE_TITLE, ALERT_RATE_REACHED, ALERT_RATE_DROPPED,
    ALERT_RATE_CONTENT, ALERT_DEPOSIT_TITLE, ALERT_DEPOSIT_CONTENT,
)


def build_rate_alert_card(pair: str, current_rate: float, threshold: float, direction: str, bot_name: str = "PayWatch") -> str:
    if direction == ">=":
        desc = ALERT_RATE_REACHED.format(threshold=threshold)
    else:
        desc = ALERT_RATE_DROPPED.format(threshold=threshold)

    card = {
        "header": {
            "title": {"tag": "plain_text", "content": ALERT_RATE_TITLE},
            "template": "green",
        },
        "elements": [
            {
                "tag": "div",
                "text": {"tag": "lark_md", "content": ALERT_RATE_CONTENT.format(pair=pair, current_rate=current_rate, desc=desc)},
            },
            {"tag": "hr"},
            {
                "tag": "note",
                "elements": [{"tag": "plain_text", "content": CARD_FOOTER.format(bot_name=bot_name)}],
            },
        ],
    }
    return json.dumps(card, ensure_ascii=False)


def build_deposit_alert_card(platform: str, currency: str, amount: float, bot_name: str = "PayWatch") -> str:
    card = {
        "header": {
            "title": {"tag": "plain_text", "content": ALERT_DEPOSIT_TITLE},
            "template": "blue",
        },
        "elements": [
            {
                "tag": "div",
                "text": {"tag": "lark_md", "content": ALERT_DEPOSIT_CONTENT.format(platform=platform, currency=currency, amount=amount)},
            },
            {"tag": "hr"},
            {
                "tag": "note",
                "elements": [{"tag": "plain_text", "content": CARD_FOOTER.format(bot_name=bot_name)}],
            },
        ],
    }
    return json.dumps(card, ensure_ascii=False)
