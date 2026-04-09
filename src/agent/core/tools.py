from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Mapping

from .types import JSONDict, JSONSchema


class ToolError(RuntimeError):
    pass


class BaseTool(ABC):
    """
    Tool interface (DIP/OCP).
    Agent depends on this abstraction, not concrete tools.
    """

    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def description(self) -> str: ...

    @abstractmethod
    def get_declaration(self) -> JSONSchema:
        """
        Gemini function calling schema for this tool.
        Must include: name, description, parameters (JSON Schema).
        """

    @abstractmethod
    def execute(self, arguments: Mapping[str, Any]) -> JSONDict:
        """
        Execute tool logic. Must return JSON-serializable dict.
        """

