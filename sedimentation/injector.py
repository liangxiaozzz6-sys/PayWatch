"""生成 system prompt 注入片段（渐进式披露：仅注入标签）"""
from config import SEDIMENTATION_MAX_PROMPT_SKILLS
from prompt.messages import SKILL_SECTION_TITLE, SKILL_SECTION_INTRO


def build_skill_hints(skill_labels: list[dict], max_skills: int = SEDIMENTATION_MAX_PROMPT_SKILLS) -> str:
    """从 skill labels 生成轻量提示，引导 LLM 按需调用 _fetch_skill 获取详情"""
    if not skill_labels:
        return ""

    top = sorted(skill_labels, key=lambda s: s.get("confidence", 0), reverse=True)[:max_skills]

    lines = [
        SKILL_SECTION_TITLE,
        SKILL_SECTION_INTRO,
        "",
    ]
    for skill in top:
        lines.append(f"- {skill['id']}：{skill['label']}")

    return "\n".join(lines)
