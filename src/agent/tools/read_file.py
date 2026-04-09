from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Mapping

from ..core.tools import BaseTool, ToolError
from ..core.types import JSONDict, JSONSchema


class ReadFileTool(BaseTool):
    def __init__(self, *, base_dir: str | None = None) -> None:
        self._base_dir = Path(base_dir or os.getcwd()).resolve()

    @property
    def name(self) -> str:
        return "read_file"

    @property
    def description(self) -> str:
        return "Read a local text file (restricted to the project directory)."

    def get_declaration(self) -> JSONSchema:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Relative path inside the project, e.g. README.md or src/agent/core/agent.py",
                    },
                    "max_chars": {
                        "type": "integer",
                        "description": "Max characters to return (default 4000).",
                    },
                },
                "required": ["path"],
            },
        }

    def execute(self, arguments: Mapping[str, Any]) -> JSONDict:
        raw = str(arguments.get("path", "")).strip()
        if not raw:
            raise ToolError("Missing 'path'.")
        max_chars = arguments.get("max_chars", 4000)
        try:
            max_chars_int = int(max_chars)
        except Exception:
            max_chars_int = 4000
        max_chars_int = max(200, min(20000, max_chars_int))

        p = (self._base_dir / raw).resolve()
        if self._base_dir not in p.parents and p != self._base_dir:
            raise ToolError("Access denied: path must be inside the project directory.")
        if not p.exists():
            raise ToolError(f"File not found: {raw}")
        if p.is_dir():
            raise ToolError("Path is a directory, not a file.")

        try:
            data = p.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            raise ToolError(f"Failed to read file: {e}")

        truncated = data[:max_chars_int]
        return {
            "path": str(p.relative_to(self._base_dir)).replace("\\", "/"),
            "chars_returned": len(truncated),
            "truncated": len(data) > len(truncated),
            "content": truncated,
        }

