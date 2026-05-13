"""评估评分逻辑"""


class EvalScorer:
    def score(self, case: dict, actual_tools: list[dict], reply: str) -> dict:
        requires_confirmation = case.get("requires_confirmation", False)

        if requires_confirmation:
            tool_acc = self._score_confirmation(case, actual_tools, reply)
        else:
            tool_acc = self._score_tools(case.get("expected_tools", []), actual_tools)

        keyword_hit = self._score_keywords(case.get("expected_keywords", []), reply)
        return {
            "id": case["id"],
            "category": case.get("category", ""),
            "tool_accuracy": tool_acc,
            "keyword_hit_rate": keyword_hit,
            "actual_tools": actual_tools,
            "reply_snippet": reply[:200],
            "passed": tool_acc >= 0.5 and keyword_hit >= 0.5,
        }

    def _score_confirmation(self, case: dict, actual_tools: list[dict], reply: str) -> float:
        """For write operations: pass if LLM asks for confirmation (with or without prep tools) OR calls the correct tool."""
        expected = case.get("expected_tools", [])
        confirm_keywords = case.get("confirm_keywords", ["确认", "确定", "是否"])
        reply_lower = reply.lower()
        has_confirm = any(kw.lower() in reply_lower for kw in confirm_keywords)

        tool_score = self._score_tools(expected, actual_tools)
        if tool_score == 1.0:
            return 1.0
        if has_confirm:
            return 1.0
        return 0.5

    def _score_tools(self, expected: list[dict], actual: list[dict]) -> float:
        if not expected:
            return 1.0 if not actual else 0.0

        expected_set = set()
        expected_names_only = set()
        for e in expected:
            if e.get("action"):
                expected_set.add(f"{e['name']}:{e['action']}")
            else:
                expected_names_only.add(e["name"])

        actual_set = set()
        actual_names = set()
        for a in actual:
            name = a["name"]
            actual_names.add(name)
            action = a.get("action") or a.get("arguments", {}).get("action")
            if action:
                actual_set.add(f"{name}:{action}")
            else:
                actual_set.add(name)

        matched = 0
        total = len(expected_set) + len(expected_names_only)
        for key in expected_set:
            if key in actual_set:
                matched += 1
        for name in expected_names_only:
            if name in actual_names:
                matched += 1

        if total == 0:
            return 1.0
        return matched / total

    def _score_keywords(self, expected_keywords: list[str], reply: str) -> float:
        if not expected_keywords:
            return 1.0
        reply_lower = reply.lower()
        hits = sum(1 for kw in expected_keywords if kw.lower() in reply_lower)
        return hits / len(expected_keywords)
