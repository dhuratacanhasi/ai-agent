from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping

from ..core.tools import BaseTool, ToolError
from ..core.types import JSONDict, JSONSchema


class TimeNowTool(BaseTool):
    @property
    def name(self) -> str:
        return "time_now"

    @property
    def description(self) -> str:
        return "Get the current time (UTC or a given IANA timezone)."

    def get_declaration(self) -> JSONSchema:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "Optional IANA timezone, e.g. Europe/Prague. If omitted, UTC is used.",
                    }
                },
                "required": [],
            },
        }

    def execute(self, arguments: Mapping[str, Any]) -> JSONDict:
        tz_name = (arguments.get("timezone") or "").strip()
        if not tz_name:
            now = datetime.now(timezone.utc)
            return {"timezone": "UTC", "iso": now.isoformat()}

        try:
            from zoneinfo import ZoneInfo  # py3.9+

            now = datetime.now(ZoneInfo(tz_name))
            return {"timezone": tz_name, "iso": now.isoformat()}
        except Exception:
            raise ToolError("Invalid timezone. Use an IANA tz like 'Europe/Belgrade' or omit for UTC.")

