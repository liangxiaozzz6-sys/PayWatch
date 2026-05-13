"""Skill 沉淀详情获取工具（渐进式披露）"""
import json
from tools.base import BaseTool
from sedimentation.store import SedimentationStore
from prompt.tool_desc import TOOL_DESCRIPTIONS
from prompt.messages import SKILL_NOT_FOUND


class SkillTool(BaseTool):
    name = "_fetch_skill"
    description = TOOL_DESCRIPTIONS["_fetch_skill"]["description"]
    parameters = TOOL_DESCRIPTIONS["_fetch_skill"]["parameters"]

    def execute(self, skill_ids: list[str] = None) -> str:
        store = SedimentationStore()
        details = store.get_skill_details(skill_ids or [])
        if not details:
            return json.dumps({"message": SKILL_NOT_FOUND}, ensure_ascii=False)

        result = []
        for skill in details:
            seq_desc = " → ".join(
                f"{t['name']}({t['action']})" if t.get("action") else t["name"]
                for t in skill["tool_sequence"]
            )
            result.append({
                "id": skill["id"],
                "intent_examples": skill["intent_examples"],
                "recommended_sequence": seq_desc,
                "tool_sequence": skill["tool_sequence"],
                "confidence": skill["confidence"],
                "success_rate": skill["success_rate"],
            })
        return json.dumps(result, ensure_ascii=False)
