"""质量评估 + 置信度计算 + 状态流转"""
from datetime import datetime

from config import SEDIMENTATION_CONFIDENCE_THRESHOLD
from tools.base import get_tool


def compute_confidence(observation_count: int, success_rate: float, last_seen: str) -> float:
    """计算 skill 置信度 [0, 1]"""
    freq_score = min(observation_count / 20.0, 1.0)
    quality_score = success_rate

    recency_days = 0
    if last_seen:
        try:
            last_dt = datetime.fromisoformat(last_seen)
            recency_days = (datetime.now() - last_dt).days
        except (ValueError, TypeError):
            recency_days = 30
    recency_score = max(0.0, 1.0 - recency_days / 30.0)

    return round(0.5 * freq_score + 0.35 * quality_score + 0.15 * recency_score, 4)


def update_status(skill: dict, threshold: float = SEDIMENTATION_CONFIDENCE_THRESHOLD) -> str:
    """根据置信度决定状态"""
    confidence = skill.get("confidence", 0)
    if confidence >= threshold:
        return "active"
    elif confidence >= threshold - 0.2:
        return "candidate"
    else:
        return "retired"


def validate_tool_sequence(skill: dict) -> bool:
    """验证 skill 中的工具是否仍存在于 registry"""
    for tc in skill.get("tool_sequence", []):
        if get_tool(tc["name"]) is None:
            return False
    return True


def evaluate_skills(skills: list[dict]) -> list[dict]:
    """对所有 skill 重新计算置信度并更新状态"""
    for skill in skills:
        if not validate_tool_sequence(skill):
            skill["status"] = "retired"
            continue

        skill["confidence"] = compute_confidence(
            skill.get("observation_count", 0),
            skill.get("success_rate", 0),
            skill.get("last_seen", ""),
        )
        skill["status"] = update_status(skill)

    return skills
