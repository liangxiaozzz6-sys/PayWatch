"""周报卡片模板"""
import json
from datetime import datetime, timedelta

from prompt.card_text import (
    CARD_FOOTER, REPORT_TITLE, REPORT_TOTAL, REPORT_PLATFORM_HEADER,
    REPORT_RATE_HEADER, REPORT_NO_DATA, REPORT_TABLE_HEADER,
)


def build_weekly_report_card(report_data: dict, rate_data: list, bot_name: str = "PayWatch") -> str:
    now = datetime.now()
    week_start = (now - timedelta(days=7)).strftime("%m.%d")
    week_end = now.strftime("%m.%d")

    total_cny = report_data.get("total_cny_equivalent", 0)
    total_txn = report_data.get("total_transactions", 0)

    platform_lines = []
    by_platform = report_data.get("by_platform", {})
    for name, info in by_platform.items():
        amt = info.get("amount", 0)
        cnt = info.get("count", 0)
        platform_lines.append(f"| {name} | {amt:,.2f} | {cnt} |")

    platform_table = ""
    if platform_lines:
        platform_table = REPORT_TABLE_HEADER + "\n" + "\n".join(platform_lines)

    rate_lines = []
    for r in rate_data:
        pair = r.get("currency_pair", "")
        current = r.get("current_rate", 0)
        change = r.get("change_7d", 0)
        sign = "+" if change >= 0 else ""
        rate_lines.append(f"- {pair}: **{current:.4f}** ({sign}{change:.4f})")

    rate_section = "\n".join(rate_lines) if rate_lines else REPORT_NO_DATA

    elements = [
        {
            "tag": "div",
            "text": {"tag": "lark_md", "content": REPORT_TOTAL.format(total_cny=total_cny, total_txn=total_txn)},
        },
    ]

    if platform_table:
        elements.append({"tag": "hr"})
        elements.append({
            "tag": "div",
            "text": {"tag": "lark_md", "content": f"{REPORT_PLATFORM_HEADER}\n{platform_table}"},
        })

    elements.append({"tag": "hr"})
    elements.append({
        "tag": "div",
        "text": {"tag": "lark_md", "content": f"{REPORT_RATE_HEADER}\n{rate_section}"},
    })

    elements.append({"tag": "hr"})
    elements.append({
        "tag": "note",
        "elements": [{"tag": "plain_text", "content": CARD_FOOTER.format(bot_name=bot_name)}],
    })

    card = {
        "header": {
            "title": {"tag": "plain_text", "content": REPORT_TITLE.format(week_start=week_start, week_end=week_end)},
            "template": "blue",
        },
        "elements": elements,
    }
    return json.dumps(card, ensure_ascii=False)
