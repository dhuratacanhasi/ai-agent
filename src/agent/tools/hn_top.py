from __future__ import annotations

from typing import Any, Mapping

import requests

from ..core.tools import BaseTool, ToolError
from ..core.types import JSONDict, JSONSchema


class HackerNewsTopTool(BaseTool):
    @property
    def name(self) -> str:
        return "hn_top"

    @property
    def description(self) -> str:
        return "Fetch top Hacker News stories (public API)."

    def get_declaration(self) -> JSONSchema:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "description": "How many items to return (default 5, max 20)."}
                },
                "required": [],
            },
        }

    def execute(self, arguments: Mapping[str, Any]) -> JSONDict:
        limit = arguments.get("limit", 5)
        try:
            n = int(limit)
        except Exception:
            n = 5
        n = max(1, min(20, n))

        base = "https://hacker-news.firebaseio.com/v0"
        try:
            ids_resp = requests.get(f"{base}/topstories.json", timeout=15)
            ids_resp.raise_for_status()
            ids = ids_resp.json()
            if not isinstance(ids, list) or not ids:
                raise ToolError("No top stories available.")
            ids = ids[:n]
        except ToolError:
            raise
        except Exception as e:
            raise ToolError(f"Failed to fetch topstories: {e}")

        items: list[dict[str, Any]] = []
        for _id in ids:
            try:
                item_resp = requests.get(f"{base}/item/{_id}.json", timeout=15)
                item_resp.raise_for_status()
                it = item_resp.json() or {}
                items.append(
                    {
                        "id": it.get("id", _id),
                        "title": it.get("title"),
                        "url": it.get("url"),
                        "score": it.get("score"),
                        "by": it.get("by"),
                    }
                )
            except Exception:
                items.append({"id": _id, "error": "failed to fetch item"})

        return {"limit": n, "items": items, "source": "hacker-news.firebaseio.com"}

