"""Agent 事件序列 → 飞书 Interactive Card JSON"""
import json
import re

from prompt.card_text import (
    CARD_FOOTER, PROGRESS_SECTION_TITLE, PROGRESS_THINKING,
    PROGRESS_DONE, ERROR_PREFIX,
)


def _sanitize_lark_md(text: str) -> str:
    """将标准 Markdown 转换为飞书 lark_md 兼容格式"""
    lines = text.split("\n")
    result = []
    in_code_block = False

    for line in lines:
        if line.strip().startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            result.append(line)
            continue

        # ## 标题 → **标题**
        heading_match = re.match(r'^#{1,6}\s+(.+)$', line)
        if heading_match:
            result.append(f"**{heading_match.group(1)}**")
            continue

        # > 引用 → 去掉 > 前缀
        if line.startswith("> "):
            result.append(line[2:])
            continue

        # 有序列表 1. → -
        ordered_match = re.match(r'^(\s*)\d+\.\s+(.+)$', line)
        if ordered_match:
            result.append(f"{ordered_match.group(1)}- {ordered_match.group(2)}")
            continue

        # | 表格行 → 去掉 | 用空格对齐
        if line.strip().startswith("|") and line.strip().endswith("|"):
            # 跳过分隔行 |---|---|
            if re.match(r'^\|[\s\-:|]+\|$', line.strip()):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            result.append("  ".join(cells))
            continue

        result.append(line)

    return "\n".join(result)


def build_progress_card(steps: list[str], current_action: str = "", bot_name: str = "PayWatch") -> str:
    """构建处理中的进度卡片"""
    elements = []

    lines = [f"✓ {s}" for s in steps]
    if current_action:
        lines.append(f"⏳ {current_action}...")

    if lines:
        step_md = "\n".join(lines)
        elements.append({
            "tag": "div",
            "text": {"tag": "lark_md", "content": f"{PROGRESS_SECTION_TITLE}\n{step_md}"},
        })
    else:
        elements.append({
            "tag": "div",
            "text": {"tag": "lark_md", "content": PROGRESS_THINKING},
        })

    elements.append({"tag": "hr"})
    elements.append({
        "tag": "note",
        "elements": [{"tag": "plain_text", "content": CARD_FOOTER.format(bot_name=bot_name)}],
    })

    card = {
        "config": {"wide_screen_mode": True},
        "header": {
            "title": {"tag": "plain_text", "content": bot_name},
            "template": "blue",
        },
        "elements": elements,
    }
    return json.dumps(card, ensure_ascii=False)


def build_final_card(steps: list[str], reply_text: str, bot_name: str = "PayWatch") -> str:
    """构建最终完成的卡片"""
    elements = []

    if steps:
        step_md = "\n".join(f"✓ {s}" for s in steps)
        elements.append({
            "tag": "div",
            "text": {"tag": "lark_md", "content": f"{PROGRESS_SECTION_TITLE}\n{step_md}"},
        })
        elements.append({"tag": "hr"})

    if reply_text:
        elements.append({
            "tag": "div",
            "text": {"tag": "lark_md", "content": _sanitize_lark_md(reply_text)},
        })
    else:
        elements.append({
            "tag": "div",
            "text": {"tag": "lark_md", "content": PROGRESS_DONE},
        })

    elements.append({"tag": "hr"})
    elements.append({
        "tag": "note",
        "elements": [{"tag": "plain_text", "content": CARD_FOOTER.format(bot_name=bot_name)}],
    })

    card = {
        "config": {"wide_screen_mode": True},
        "header": {
            "title": {"tag": "plain_text", "content": bot_name},
            "template": "blue",
        },
        "elements": elements,
    }
    return json.dumps(card, ensure_ascii=False)


def build_card(events: list[dict], bot_name: str = "PayWatch") -> str:
    """兼容旧接口：从完整事件列表构建卡片"""
    steps = []
    reply_text = ""
    for ev in events:
        ev_type = ev.get("type")
        if ev_type == "step" and ev.get("action") == "tool_call":
            steps.append(ev.get("detail", ""))
        elif ev_type == "done":
            reply_text = ev.get("full_reply", "")
    return build_final_card(steps, reply_text, bot_name)


def build_error_card(error_msg: str, bot_name: str = "PayWatch") -> str:
    card = {
        "config": {"wide_screen_mode": True},
        "header": {
            "title": {"tag": "plain_text", "content": bot_name},
            "template": "red",
        },
        "elements": [
            {
                "tag": "div",
                "text": {"tag": "lark_md", "content": ERROR_PREFIX.format(error_msg=error_msg)},
            },
            {"tag": "hr"},
            {
                "tag": "note",
                "elements": [{"tag": "plain_text", "content": CARD_FOOTER.format(bot_name=bot_name)}],
            },
        ],
    }
    return json.dumps(card, ensure_ascii=False)
