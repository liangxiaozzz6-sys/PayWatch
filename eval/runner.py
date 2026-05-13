"""评估运行器：加载 cases，运行 agent，收集结果"""
import json
import time
from datetime import datetime

import tools as _tools_reg  # noqa: trigger registration
from agent.agent import PayWatchAgent
from eval.scorer import EvalScorer


class EvalRunner:
    def __init__(self, cases_path: str = "eval/cases.json"):
        with open(cases_path, "r", encoding="utf-8") as f:
            self.cases = json.load(f)
        self.scorer = EvalScorer()

    def run_all(self) -> dict:
        results = []
        for case in self.cases:
            result = self._run_single(case)
            results.append(result)

        return self._build_report(results)

    def _run_single(self, case: dict) -> dict:
        agent = PayWatchAgent()
        tool_calls_captured = []

        original_execute = agent._execute_tool_call

        def capturing_execute(tc):
            args = json.loads(tc.function.arguments)
            tool_calls_captured.append({
                "name": tc.function.name,
                "arguments": args,
                "action": args.get("action"),
            })
            return original_execute(tc)

        agent._execute_tool_call = capturing_execute

        start = time.time()
        reply = ""
        error = None
        try:
            reply = agent.chat(case["input"])
        except Exception as e:
            error = str(e)

        elapsed = (time.time() - start) * 1000
        score = self.scorer.score(case, tool_calls_captured, reply)
        score["elapsed_ms"] = round(elapsed, 1)
        score["error"] = error
        return score

    def _build_report(self, results: list[dict]) -> dict:
        total = len(results)
        passed = sum(1 for r in results if r["passed"])
        failed = total - passed

        tool_scores = [r["tool_accuracy"] for r in results if r.get("error") is None]
        kw_scores = [r["keyword_hit_rate"] for r in results if r.get("error") is None]

        by_category = {}
        for r in results:
            cat = r.get("category", "unknown")
            if cat not in by_category:
                by_category[cat] = {"count": 0, "tool_scores": [], "kw_scores": []}
            by_category[cat]["count"] += 1
            if r.get("error") is None:
                by_category[cat]["tool_scores"].append(r["tool_accuracy"])
                by_category[cat]["kw_scores"].append(r["keyword_hit_rate"])

        category_summary = {}
        for cat, data in by_category.items():
            category_summary[cat] = {
                "count": data["count"],
                "avg_tool_accuracy": round(sum(data["tool_scores"]) / len(data["tool_scores"]), 3) if data["tool_scores"] else 0,
                "avg_keyword_hit_rate": round(sum(data["kw_scores"]) / len(data["kw_scores"]), 3) if data["kw_scores"] else 0,
            }

        return {
            "timestamp": datetime.now().isoformat(),
            "total": total,
            "passed": passed,
            "failed": failed,
            "avg_tool_accuracy": round(sum(tool_scores) / len(tool_scores), 3) if tool_scores else 0,
            "avg_keyword_hit_rate": round(sum(kw_scores) / len(kw_scores), 3) if kw_scores else 0,
            "by_category": category_summary,
            "details": results,
        }
