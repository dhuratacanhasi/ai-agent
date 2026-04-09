from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class LLMClient(ABC):
    """
    Abstraction for the LLM backend (DIP).
    Lets us swap Gemini/OpenRouter without changing Agent/tools/memory.
    """

    @abstractmethod
    def generate(self, *, tool_declarations: list[dict[str, Any]], messages: list[dict[str, Any]]) -> Any: ...

    @abstractmethod
    def extract_text(self, response: Any) -> str: ...

    @abstractmethod
    def extract_tool_calls(self, response: Any) -> list[dict[str, Any]]: ...

    @abstractmethod
    def build_tool_result_messages(self, *, tool_call: dict[str, Any], payload: dict[str, Any]) -> list[dict[str, Any]]: ...

