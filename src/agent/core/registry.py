from __future__ import annotations

from typing import Any, Dict, Iterable, Mapping

from .tools import BaseTool, ToolError
from .types import JSONDict, JSONSchema


class ToolRegistry:
    """
    Registry/Factory for tools.
    Add tools without touching Agent (OCP).
    """

    def __init__(self) -> None:
        self._tools: Dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        if tool.name in self._tools:
            raise ValueError(f"Tool already registered: {tool.name}")
        self._tools[tool.name] = tool

    def get(self, name: str) -> BaseTool:
        try:
            return self._tools[name]
        except KeyError as e:
            raise ToolError(f"Unknown tool: {name}") from e

    def list_tools(self) -> Iterable[BaseTool]:
        return self._tools.values()

    def get_declarations(self) -> list[JSONSchema]:
        return [t.get_declaration() for t in self._tools.values()]

    def execute(self, name: str, arguments: Mapping[str, Any]) -> JSONDict:
        tool = self.get(name)
        try:
            return tool.execute(arguments)
        except ToolError:
            raise
        except Exception as e:
            raise ToolError(f"Tool '{name}' failed: {e}") from e

