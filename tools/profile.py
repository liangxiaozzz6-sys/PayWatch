import json
from tools.base import BaseTool
from tools.context import get_open_id
from memory.user_profile import UserProfile
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import PROFILE_NO_DATA


class ProfileTool(BaseTool):
    name = "_fetch_profile"
    description = TOOL_DESCRIPTIONS["_fetch_profile"]["description"]
    parameters = TOOL_DESCRIPTIONS["_fetch_profile"]["parameters"]

    def execute(self, keys: list[str] = None) -> str:
        profile = UserProfile(open_id=get_open_id())
        values = profile.get_values(keys or [])
        if not values:
            return json.dumps({"message": PROFILE_NO_DATA}, ensure_ascii=False)
        return json.dumps(values, ensure_ascii=False)
