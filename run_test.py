"""自动化功能测试：模拟 20+ 轮对话，覆盖所有功能"""
import sys
import io
import json
import time
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, '.')

import tools  # noqa: trigger registration
from agent.agent import PayWatchAgent

agent = PayWatchAgent()

TEST_QUERIES = [
    # 基础查询
    "我的余额多少？",
    "查一下美元余额",
    "最近一周到账情况",
    "查一下Amazon US平台的到账记录",
    "有没有异常交易？",
    # 汇率相关
    "美元汇率多少？",
    "所有币种的汇率都查一下",
    "美元该结汇吗？",
    # 策略分析
    "帮我分析下美元的MA均线信号",
    "我设了目标汇率7.30，到了吗？",
    "如果我要结汇5000美元，分3批怎么样？",
    # 报表
    "这个月收了多少？",
    "本周收款报表",
    # 画像相关（测试渐进式披露）
    "根据我的情况给个结汇建议",
    "我比较保守，一般不会一次性全结",
    "我主要做3C电子产品",
    # 多轮追问
    "刚才说的异常交易具体是哪笔？",
    "欧元呢？欧元汇率怎么样",
    "马币余额有多少在途的？",
    # 模糊输入
    "帮我看看",
    # 复杂场景
    "对比下一次性结汇和分批结汇哪个划算",
    "最近30天有没有超期未到账的？",
]

results = []
issues = []

print(f"{'='*60}")
print(f"PayWatch Agent 功能测试")
print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"总轮次: {len(TEST_QUERIES)}")
print(f"{'='*60}\n")

for i, query in enumerate(TEST_QUERIES, 1):
    print(f"\n{'─'*60}")
    print(f"[Round {i:02d}] 用户: {query}")
    print(f"{'─'*60}")

    start = time.time()
    steps = []
    reply = ""
    error = None

    try:
        for event in agent.chat_stream(query):
            if event["type"] == "step":
                steps.append(event)
                step_info = f"  Step {event['step']}: {event['detail']}"
                print(step_info)
            elif event["type"] == "token":
                reply += event["content"]
            elif event["type"] == "done":
                reply = event["full_reply"]
    except Exception as e:
        error = str(e)
        print(f"  [ERROR] {error}")

    elapsed = round(time.time() - start, 2)

    if reply:
        print(f"\n  回复 ({elapsed}s, {len(reply)} chars):")
        # Print first 300 chars
        display = reply[:300] + ("..." if len(reply) > 300 else "")
        for line in display.split('\n'):
            print(f"    {line}")

    result = {
        "round": i,
        "query": query,
        "steps": len(steps),
        "reply_length": len(reply),
        "elapsed": elapsed,
        "error": error,
        "has_fetch_profile": any("_fetch_profile" in str(s) for s in steps),
    }
    results.append(result)

    # Check for issues
    if error:
        issues.append(f"Round {i}: ERROR - {error}")
    elif not reply:
        issues.append(f"Round {i}: 空回复")
    elif elapsed > 30:
        issues.append(f"Round {i}: 响应过慢 ({elapsed}s)")
    elif len(reply) < 10:
        issues.append(f"Round {i}: 回复过短 ({len(reply)} chars)")

print(f"\n\n{'='*60}")
print("测试结果汇总")
print(f"{'='*60}")
print(f"总轮次: {len(results)}")
print(f"成功: {sum(1 for r in results if not r['error'])}")
print(f"失败: {sum(1 for r in results if r['error'])}")
print(f"平均响应时间: {sum(r['elapsed'] for r in results) / len(results):.2f}s")
print(f"总字符输出: {sum(r['reply_length'] for r in results)}")

if issues:
    print(f"\n发现问题 ({len(issues)}):")
    for issue in issues:
        print(f"  - {issue}")
else:
    print("\n无问题发现")

# Save detailed results
output = {
    "test_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "total_rounds": len(results),
    "success": sum(1 for r in results if not r["error"]),
    "failed": sum(1 for r in results if r["error"]),
    "avg_elapsed": round(sum(r["elapsed"] for r in results) / len(results), 2),
    "issues": issues,
    "results": results,
}

with open("docs/test_results.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(f"\n详细结果已保存到 docs/test_results.json")
