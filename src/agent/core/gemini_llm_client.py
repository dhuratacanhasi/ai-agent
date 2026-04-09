from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from google import genai
from google.genai import types

from .llm_client import LLMClient


@dataclass(frozen=True)
class GeminiLLMConfig:
    model_name: str = "gemini-2.5-flash"
    temperature: float = 0.2
    max_output_tokens: int = 1024


class GeminiLLMClient(LLMClient):
    """
    LLMClient implementation using google-genai (Gemini Developer API).
    Uses manual function calling (disable automatic_function_calling).
    """

    def __init__(self, config: Optional[GeminiLLMConfig] = None) -> None:
        self._cfg = config or GeminiLLMConfig()
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("Missing GEMINI_API_KEY environment variable.")
        self._client = genai.Client(api_key=api_key)

    def generate(self, *, tool_declarations: list[dict[str, Any]], messages: list[dict[str, Any]]) -> Any:
        tool = types.Tool(
            function_declarations=[
                types.FunctionDeclaration(
                    name=d["name"],
                    description=d.get("description", ""),
                    parameters_json_schema=d.get("parameters", {}),
                )
                for d in tool_declarations
            ]
        )

        contents = self._messages_to_contents(messages)
        return self._client.models.generate_content(
            model=self._cfg.model_name,
            contents=contents,
            config=types.GenerateContentConfig(
                temperature=self._cfg.temperature,
                max_output_tokens=self._cfg.max_output_tokens,
                tools=[tool],
                automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
            ),
        )

    def extract_text(self, response: Any) -> str:
        try:
            return (response.text or "").strip()
        except Exception:
            return ""

    def extract_tool_calls(self, response: Any) -> list[dict[str, Any]]:
        calls: list[dict[str, Any]] = []
        try:
            fcs = response.function_calls or []
            for fc_part in fcs:
                name = getattr(fc_part, "name", None)
                fc = getattr(fc_part, "function_call", None)
                args = getattr(fc, "args", None) if fc else None
                if name:
                    calls.append({"id": None, "name": name, "args": dict(args) if args else {}})
        except Exception:
            return []
        return calls

    def build_tool_result_messages(self, *, tool_call: dict[str, Any], payload: dict[str, Any]) -> List[dict[str, Any]]:
        # We can't carry typed Content through Agent after refactor; keep it as a plain assistant message.
        # Gemini will still see the tool output in text form in subsequent turns.
        return [{"role": "tool", "content": __import__("json").dumps(payload, ensure_ascii=False)}]

    def _messages_to_contents(self, messages: list[dict[str, Any]]) -> list[types.Content]:
        out: list[types.Content] = []
        for m in messages:
            role = m.get("role")
            text = m.get("content") or ""
            if role == "user":
                out.append(types.Content(role="user", parts=[types.Part.from_text(text=text)]))
            elif role == "tool":
                out.append(types.Content(role="tool", parts=[types.Part.from_text(text=text)]))
            else:
                out.append(types.Content(role="model", parts=[types.Part.from_text(text=text)]))
        return out

