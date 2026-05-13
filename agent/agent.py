import json
import time
from typing import Generator

from openai import OpenAI

from agent.schema import Message, ToolCall, ToolResult
from tools.base import get_all_tools, get_tool
from memory.conversation import ConversationMemory
from memory.user_profile import UserProfile
from prompt.system import build_system_prompt
from prompt.tool_desc import TOOL_NAMES_CN
from prompt.messages import (
    TOOL_NOT_FOUND, FALLBACK_REPLY, CONFIRMATION_PENDING_MSG,
    CONFIRMATION_REPLY, STEP_THINKING, STEP_GENERATING,
)
from config import QWEN_API_KEY, QWEN_BASE_URL, QWEN_MODEL, LOG_ENABLED, LOG_DIR, SEDIMENTATION_ENABLED
from tools.context import set_open_id


class PayWatchAgent:
    def __init__(self, open_id: str = "__global__"):
        self._open_id = open_id
        self.client = OpenAI(api_key=QWEN_API_KEY, base_url=QWEN_BASE_URL)
        self.conversation = ConversationMemory()
        self.user_profile = UserProfile(open_id=open_id)
        self.tools = get_all_tools()
        self.conversation.set_profile_update_callback(self.user_profile.update_from_conversation)
        self._trace = None
        if LOG_ENABLED:
            from observability.trace_logger import TraceLogger
            self._trace = TraceLogger(LOG_DIR)
        self._skill_store = None
        if SEDIMENTATION_ENABLED:
            from sedimentation.store import SedimentationStore
            self._skill_store = SedimentationStore()

    def _get_tool_schemas(self) -> list[dict]:
        return [t.to_function_schema() for t in self.tools]

    def _build_messages(self) -> list[dict]:
        skill_hints = ""
        if self._skill_store:
            from sedimentation.injector import build_skill_hints
            skill_labels = self._skill_store.get_labels()
            skill_hints = build_skill_hints(skill_labels)
        system_prompt = build_system_prompt(
            user_profile_labels=self.user_profile.get_labels(),
            conversation_summary=self.conversation.get_summary(),
            skill_hints=skill_hints,
        )
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(self.conversation.get_messages())
        return messages

    def _call_llm(self, messages: list[dict]):
        return self.client.chat.completions.create(
            model=QWEN_MODEL,
            messages=messages,
            tools=self._get_tool_schemas() or None,
            temperature=0.7,
            max_tokens=4096,
        )

    def _call_llm_stream(self, messages: list[dict]):
        return self.client.chat.completions.create(
            model=QWEN_MODEL,
            messages=messages,
            tools=self._get_tool_schemas() or None,
            temperature=0.7,
            max_tokens=4096,
            stream=True,
        )

    def _needs_confirmation(self, tool_call) -> bool:
        """判断工具调用是否需要用户确认"""
        name = tool_call.function.name
        tool = get_tool(name)
        if not tool or not tool.requires_confirmation:
            return False
        try:
            args = json.loads(tool_call.function.arguments)
        except (json.JSONDecodeError, TypeError):
            return False
        action = args.get("action", "")
        return action in ("create", "lock_fx", "apply", "cancel", "create_refund")

    def _execute_tool_call(self, tool_call) -> ToolResult:
        name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)
        tool = get_tool(name)
        if tool is None:
            result_content = TOOL_NOT_FOUND.format(name=name)
        else:
            result_content = tool.execute(**arguments)
        return ToolResult(
            tool_call_id=tool_call.id,
            name=name,
            content=result_content,
        )

    def _format_tool_detail(self, name: str, arguments_str: str) -> str:
        """格式化工具调用的展示信息，包含具体参数"""
        tool_cn = TOOL_NAMES_CN.get(name, name)
        try:
            args = json.loads(arguments_str)
            if args:
                params = ", ".join(f"{v}" for v in args.values())
                return f"{tool_cn}({params})"
        except (json.JSONDecodeError, AttributeError):
            pass
        return tool_cn

    def chat_stream(self, user_input: str) -> Generator[dict, None, None]:
        """
        流式对话，yield 事件：
        - {"type": "step", "step": int, "action": str, "detail": str}
        - {"type": "token", "content": str}
        - {"type": "done", "full_reply": str}
        """
        trace = self._trace.start_turn(user_input) if self._trace else None
        set_open_id(self._open_id)

        self.conversation.add_message({"role": "user", "content": user_input})
        messages = self._build_messages()

        step = 0
        max_iterations = 5

        step += 1
        yield {"type": "step", "step": step, "action": "thinking", "detail": STEP_THINKING}

        for _ in range(max_iterations):
            t0 = time.time()
            response = self._call_llm(messages)
            if trace:
                trace.record_llm(response, (time.time() - t0) * 1000)
            msg = response.choices[0].message

            if not msg.tool_calls:
                break

            assistant_msg = {
                "role": "assistant",
                "content": msg.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in msg.tool_calls
                ],
            }
            messages.append(assistant_msg)
            self.conversation.add_message(assistant_msg)

            confirmation_pending = False
            for tc in msg.tool_calls:
                if tc.function.name not in ("_fetch_profile", "_fetch_skill"):
                    step += 1
                    detail = self._format_tool_detail(tc.function.name, tc.function.arguments)
                    yield {
                        "type": "step",
                        "step": step,
                        "action": "tool_call",
                        "detail": detail,
                    }

                if self._needs_confirmation(tc):
                    args = json.loads(tc.function.arguments)
                    yield {
                        "type": "confirmation_required",
                        "tool_name": tc.function.name,
                        "arguments": args,
                    }
                    tool_msg = {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": CONFIRMATION_PENDING_MSG,
                    }
                    messages.append(tool_msg)
                    self.conversation.add_message(tool_msg)
                    confirmation_pending = True
                    continue

                t0 = time.time()
                result = self._execute_tool_call(tc)
                tool_latency = (time.time() - t0) * 1000
                if trace:
                    args = json.loads(tc.function.arguments)
                    has_error = "error" in (result.content or "") and "错误" in (result.content or "")
                    trace.record_tool(
                        name=tc.function.name,
                        arguments=args,
                        result=result.content,
                        latency_ms=tool_latency,
                        success=not has_error,
                        error=result.content[:100] if has_error else None,
                    )

                tool_msg = {
                    "role": "tool",
                    "tool_call_id": result.tool_call_id,
                    "content": result.content,
                }
                messages.append(tool_msg)
                self.conversation.add_message(tool_msg)

            if confirmation_pending:
                full_reply = CONFIRMATION_REPLY
                self.conversation.add_message({"role": "assistant", "content": full_reply})
                if trace:
                    trace.end_turn(full_reply)
                yield {"type": "done", "full_reply": full_reply}
                return

        step += 1
        yield {"type": "step", "step": step, "action": "generating", "detail": STEP_GENERATING}

        if msg.content and not msg.tool_calls:
            full_reply = msg.content
            for char in full_reply:
                yield {"type": "token", "content": char}
        else:
            stream = self._call_llm_stream(messages)
            full_reply = ""
            for chunk in stream:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta
                if delta and delta.content:
                    full_reply += delta.content
                    yield {"type": "token", "content": delta.content}

        if not full_reply:
            full_reply = FALLBACK_REPLY
            yield {"type": "token", "content": full_reply}

        self.conversation.add_message({"role": "assistant", "content": full_reply})
        if trace:
            trace.end_turn(full_reply)
        yield {"type": "done", "full_reply": full_reply}

    def chat(self, user_input: str) -> str:
        """非流式调用（兼容旧接口）"""
        full_reply = ""
        for event in self.chat_stream(user_input):
            if event["type"] == "done":
                full_reply = event["full_reply"]
        return full_reply
