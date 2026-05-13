"""Skill 沉淀离线运行入口

Usage: python -m sedimentation.cli [--log-dir logs/] [--dry-run]
"""
import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tools as _tools_reg  # noqa: trigger tool registration

from config import LOG_DIR
from sedimentation.miner import load_traces, mine_patterns
from sedimentation.evaluator import evaluate_skills
from sedimentation.store import SedimentationStore


def main():
    parser = argparse.ArgumentParser(description="Skill 沉淀：从 trace 日志挖掘高频模式")
    parser.add_argument("--log-dir", default=LOG_DIR, help="trace 日志目录")
    parser.add_argument("--dry-run", action="store_true", help="仅输出结果，不保存")
    args = parser.parse_args()

    print(f"加载 trace 日志: {args.log_dir}")
    traces = load_traces(args.log_dir)
    print(f"共加载 {len(traces)} 条 trace 记录")

    if not traces:
        print("无 trace 数据，退出")
        return

    print("\n挖掘工具调用模式...")
    candidates = mine_patterns(traces)
    print(f"发现 {len(candidates)} 个候选模式")

    store = SedimentationStore()
    existing = store.get_all_skills()
    existing_ids = {s["id"] for s in existing}

    new_count = 0
    for candidate in candidates:
        if candidate["id"] not in existing_ids:
            existing.append(candidate)
            new_count += 1
        else:
            for s in existing:
                if s["id"] == candidate["id"]:
                    s["observation_count"] = candidate["observation_count"]
                    s["success_rate"] = candidate["success_rate"]
                    s["avg_latency_ms"] = candidate["avg_latency_ms"]
                    s["last_seen"] = candidate["last_seen"]
                    break

    print(f"新增候选: {new_count}")

    print("\n评估置信度...")
    evaluated = evaluate_skills(existing)

    active = [s for s in evaluated if s["status"] == "active"]
    candidate_list = [s for s in evaluated if s["status"] == "candidate"]
    retired = [s for s in evaluated if s["status"] == "retired"]

    print(f"\n{'='*50}")
    print(f"结果汇总")
    print(f"{'='*50}")
    print(f"Active (注入 prompt): {len(active)}")
    print(f"Candidate (观察中):   {len(candidate_list)}")
    print(f"Retired (已退役):     {len(retired)}")

    if active:
        print(f"\nActive Skills:")
        for s in active:
            seq = " → ".join(
                f"{t['name']}({t['action']})" if t.get("action") else t["name"]
                for t in s["tool_sequence"]
            )
            print(f"  [{s['id']}] conf={s['confidence']:.3f} obs={s['observation_count']} | {seq}")
            if s.get("intent_examples"):
                print(f"    意图示例: {', '.join(s['intent_examples'])}")

    if not args.dry_run:
        non_retired = [s for s in evaluated if s["status"] != "retired"]
        store.bulk_save(non_retired)
        print(f"\n已保存到数据库 ({len(non_retired)} 条)")
    else:
        print("\n[dry-run] 未保存")


if __name__ == "__main__":
    main()
