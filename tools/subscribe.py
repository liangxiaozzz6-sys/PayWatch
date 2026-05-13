"""订阅管理工具：LLM 可调用设置/取消提醒"""
import json
from tools.base import BaseTool
from tools.context import get_open_id
from data.subscription import add_subscription, remove_subscription, list_subscriptions
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import (
    SUBSCRIBE_NO_SUBS, SUBSCRIBE_NEED_TYPE, SUBSCRIBE_SUCCESS,
    SUBSCRIBE_REMOVED, SUBSCRIBE_UNKNOWN_ACTION,
)


class SubscribeTool(BaseTool):
    name = "manage_subscription"
    description = TOOL_DESCRIPTIONS["manage_subscription"]["description"]
    parameters = TOOL_DESCRIPTIONS["manage_subscription"]["parameters"]

    def execute(self, action: str, sub_type: str = "", config: dict = None) -> str:
        open_id = get_open_id()

        if action == "list":
            subs = list_subscriptions(open_id)
            if not subs:
                return json.dumps({"message": SUBSCRIBE_NO_SUBS}, ensure_ascii=False)
            return json.dumps({"subscriptions": subs}, ensure_ascii=False)

        if not sub_type:
            return json.dumps({"error": SUBSCRIBE_NEED_TYPE}, ensure_ascii=False)

        if action == "add":
            if not config:
                config = {}
            sub_id = add_subscription(open_id, sub_type, config)
            return json.dumps({"message": SUBSCRIBE_SUCCESS, "id": sub_id, "sub_type": sub_type, "config": config}, ensure_ascii=False)

        if action == "remove":
            count = remove_subscription(open_id, sub_type, config)
            return json.dumps({"message": SUBSCRIBE_REMOVED.format(count=count), "sub_type": sub_type}, ensure_ascii=False)

        return json.dumps({"error": SUBSCRIBE_UNKNOWN_ACTION.format(action=action)}, ensure_ascii=False)
