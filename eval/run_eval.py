"""评估 CLI 入口

Usage:
    python -m eval.run_eval [--cases eval/cases.json] [--output eval/report.json]
"""
import argparse
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from eval.runner import EvalRunner


def main():
    parser = argparse.ArgumentParser(description="PayWatch Agent 离线评估")
    parser.add_argument("--cases", default="eval/cases.json", help="Golden cases 文件路径")
    parser.add_argument("--output", default="eval/report.json", help="输出报告路径")
    args = parser.parse_args()

    print(f"加载评估用例: {args.cases}")
    runner = EvalRunner(cases_path=args.cases)
    print(f"共 {len(runner.cases)} 个用例，开始评估...\n")

    report = runner.run_all()

    print(f"\n{'='*50}")
    print(f"评估完成")
    print(f"{'='*50}")
    print(f"总计: {report['total']} | 通过: {report['passed']} | 失败: {report['failed']}")
    print(f"工具准确率: {report['avg_tool_accuracy']:.1%}")
    print(f"关键词命中: {report['avg_keyword_hit_rate']:.1%}")
    print(f"\n按类别:")
    for cat, data in report["by_category"].items():
        print(f"  {cat}: {data['count']} cases, tool={data['avg_tool_accuracy']:.1%}, kw={data['avg_keyword_hit_rate']:.1%}")

    if report["failed"] > 0:
        print(f"\n失败用例:")
        for r in report["details"]:
            if not r["passed"]:
                print(f"  [{r['id']}] tool={r['tool_accuracy']:.2f} kw={r['keyword_hit_rate']:.2f} tools={[t['name'] for t in r['actual_tools']]}")

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"\n报告已保存: {args.output}")


if __name__ == "__main__":
    main()
