from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from .events import Event, EventBus, EventType
from .llm_client import LLMClient
from .memory import MemoryManager
from .registry import ToolRegistry
from .tools import ToolError
from .types import Message


@dataclass(frozen=True)
class AgentConfig:
    max_steps: int = 6  # Reason→Act→Observe cycles per user message
    system_prompt: str = (
        "You are a helpful personal assistant. "
        "If a tool can answer faster/more reliably, call the appropriate function. "
        "If you call a tool, use its output to produce the final answer. "
        "If the user asks to read local files, use read_file. "
        "If the user asks for weather, use weather. "
        "If the user asks for calculations, use calculator. "
        "If the user asks for news/top stories, use hn_top."
    )


class Agent:
    """
    Orchestrates ReAct-style loop.
    Keeps business logic out of tools and out of Gemini client (SRP).
    """

    def __init__(
        self,
        *,
        llm: LLMClient,
        registry: ToolRegistry,
        memory: MemoryManager,
        events: Optional[EventBus] = None,
        config: Optional[AgentConfig] = None,
    ) -> None:
        self._llm = llm
        self._registry = registry
        self._memory = memory
        self._events = events or EventBus()
        self._cfg = config or AgentConfig()

    @property
    def events(self) -> EventBus:
        return self._events

    def run_turn(self, user_text: str) -> str:
        # Add system prompt as first memory item (simple, portable approach).
        if not self._memory.all():
            self._memory.add(Message(role="model", content=self._cfg.system_prompt))

        self._memory.add(Message(role="user", content=user_text))

        tool_decls = [dict(d) for d in self._registry.get_declarations()]
        messages: list[dict[str, Any]] = []
        for m in self._memory.all():
            role = "user" if m.role == "user" else "assistant"
            if m.role == "tool":
                role = "tool"
            messages.append({"role": role, "content": m.content})

        last_text: str = ""
        for step in range(self._cfg.max_steps):
            self._events.emit(Event(EventType.AGENT_STEP, {"step": step}))
            try:
                resp = self._llm.generate(tool_declarations=tool_decls, messages=messages)
            except Exception as e:
                self._events.emit(Event(EventType.ERROR, {"where": "llm.generate", "error": str(e)}))
                return f"API error: {e}"

            text = self._llm.extract_text(resp)
            calls = self._llm.extract_tool_calls(resp)

            if text:
                last_text = text
                self._memory.add(Message(role="model", content=text))
                messages.append({"role": "assistant", "content": text})

            if not calls:
                return last_text or "(No response text.)"

            # Execute all function calls returned in this response.
            for c in calls:
                name = c.get("name", "")
                args = c.get("args", {}) or {}
                self._events.emit(Event(EventType.TOOL_CALLED, {"name": name, "args": args}))

                try:
                    tool_result = self._registry.execute(name, args)
                    payload: Dict[str, Any] = {"ok": True, "result": tool_result}
                except ToolError as e:
                    payload = {"ok": False, "error": str(e)}
                except Exception as e:
                    payload = {"ok": False, "error": f"Unexpected error: {e}"}

                self._events.emit(Event(EventType.TOOL_RESULT, {"name": name, "payload": payload}))
                self._memory.add(Message(role="tool", name=name, content=str(payload)))
                # Feed tool result back to the model in provider-specific format.
                for msg in self._llm.build_tool_result_messages(tool_call=c, payload=payload):
                    messages.append(msg)

            # Continue loop with updated contents (model will see tool outputs).

        return last_text or "I couldn't complete the request within the step limit."

