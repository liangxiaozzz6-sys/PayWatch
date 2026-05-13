import sys
import time
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.live import Live
from rich.text import Text
from rich.spinner import Spinner
from rich.status import Status

import tools  # noqa: F401 — trigger tool registration
from agent.agent import PayWatchAgent
from skills.daily_briefing import run_daily_briefing

console = Console()


WELCOME = """
# PayWatch — 跨境电商收款助手

你好！我是 PayWatch，你的跨境收款智能助手。

我可以帮你：
- 查询钱包余额和到账记录
- 分析汇率趋势，给出结汇建议
- 生成收款报表（周报/月报）
- 检测异常交易并预警

**快捷命令：**
- `/briefing` — 今日收款简报
- `/help` — 查看帮助
- `/quit` — 退出
"""

HELP_TEXT = """
**可用命令：**
- `/briefing` — 生成今日收款简报
- `/clear` — 清空对话历史
- `/help` — 显示帮助
- `/quit` — 退出程序

**你也可以直接用自然语言提问，例如：**
- "我的余额多少？"
- "最近一周到账情况"
- "美元该结汇吗？"
- "这个月收了多少？"
- "有没有异常交易？"
"""

STEP_ICONS = {
    "thinking": "[bold yellow]>[/bold yellow]",
    "tool_call": "[bold blue]>[/bold blue]",
    "generating": "[bold green]>[/bold green]",
}


def print_step(step: int, action: str, detail: str):
    icon = STEP_ICONS.get(action, ">")
    console.print(f"  {icon} [dim]Step {step}[/dim] {detail}")


def stream_chat(agent: PayWatchAgent, user_input: str):
    """流式展示 Agent 处理过程和最终回复"""
    console.print()
    events = agent.chat_stream(user_input)
    started_output = False

    for event in events:
        if event["type"] == "step":
            print_step(event["step"], event["action"], event["detail"])
        elif event["type"] == "token":
            if not started_output:
                console.print()
                started_output = True
            sys.stdout.write(event["content"])
            sys.stdout.flush()
        elif event["type"] == "done":
            break

    if started_output:
        sys.stdout.write("\n")
    console.print()


def main():
    console.print(Panel(Markdown(WELCOME), border_style="cyan"))

    agent = PayWatchAgent()
    console.print()

    while True:
        try:
            user_input = console.input("[bold cyan]你> [/bold cyan]").strip()
        except (KeyboardInterrupt, EOFError):
            _on_exit(agent)
            console.print("\n[dim]再见！[/dim]")
            break

        if not user_input:
            continue

        if user_input == "/quit":
            _on_exit(agent)
            console.print("[dim]再见！[/dim]")
            break
        elif user_input == "/help":
            console.print(Panel(Markdown(HELP_TEXT), border_style="blue"))
            continue
        elif user_input == "/clear":
            agent.conversation.clear()
            console.print("[dim]对话历史已清空[/dim]")
            continue
        elif user_input == "/briefing":
            console.print("[dim]正在生成简报...[/dim]")
            try:
                briefing_prompt = run_daily_briefing()
                stream_chat(agent, f"[系统触发] 请根据以下数据生成今日简报：\n{briefing_prompt}")
            except Exception as e:
                console.print(f"[red]错误：{e}[/red]")
            continue

        try:
            stream_chat(agent, user_input)
        except Exception as e:
            console.print(f"[red]错误：{e}[/red]\n")


def _on_exit(agent: PayWatchAgent):
    """退出时兜底触发画像 LLM 总结"""
    messages = agent.conversation.get_messages()
    if messages:
        try:
            agent.user_profile.update_from_conversation(messages)
        except Exception:
            pass


if __name__ == "__main__":
    main()
