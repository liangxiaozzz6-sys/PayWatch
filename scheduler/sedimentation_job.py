"""Skill 沉淀定时挖掘任务"""
import logging

from config import LOG_DIR, SEDIMENTATION_ENABLED

logger = logging.getLogger(__name__)


async def run_sedimentation_mining():
    """每日自动从 trace 日志挖掘高频工具调用模式并更新数据库"""
    if not SEDIMENTATION_ENABLED:
        return

    try:
        import tools as _tools_reg  # noqa: trigger tool registration
        from sedimentation.miner import load_traces, mine_patterns
        from sedimentation.evaluator import evaluate_skills
        from sedimentation.store import SedimentationStore

        traces = load_traces(LOG_DIR)
        if not traces:
            logger.debug("Sedimentation: no traces found, skipping")
            return

        candidates = mine_patterns(traces)
        if not candidates:
            logger.debug("Sedimentation: no patterns found")
            return

        store = SedimentationStore()
        existing = store.get_all_skills()
        existing_map = {s["id"]: s for s in existing}

        for candidate in candidates:
            if candidate["id"] in existing_map:
                s = existing_map[candidate["id"]]
                s["observation_count"] = candidate["observation_count"]
                s["success_rate"] = candidate["success_rate"]
                s["avg_latency_ms"] = candidate["avg_latency_ms"]
                s["last_seen"] = candidate["last_seen"]
            else:
                existing.append(candidate)

        evaluated = evaluate_skills(existing)
        non_retired = [s for s in evaluated if s["status"] != "retired"]
        store.bulk_save(non_retired)

        active_count = sum(1 for s in evaluated if s["status"] == "active")
        logger.info("Sedimentation mining done: %d traces → %d patterns → %d active skills",
                    len(traces), len(candidates), active_count)
    except Exception:
        logger.exception("Sedimentation mining failed")
