from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import requests

from .llm_client import LLMClient


@dataclass(frozen=True)
class OpenRouterConfig:
    model_name: str = "openai/gpt-4o-mini"
    temperature: float = 0.2
    max_tokens: int = 900
    site_url: Optional[str] = None
    site_name: Optional[str] = None


class OpenRouterClient(LLMClient):
    """
    OpenRouter uses an OpenAI-compatible Chat Completions API.
    Docs: https://openrouter.ai/docs
    """

    def __init__(self, config: Optional[OpenRouterConfig] = None) -> None:
        cfg = config or OpenRouterConfig()
        # Allow overriding model from environment (handy for CLI).
        env_model = (os.getenv("OPENROUTER_MODEL") or "").strip()
        if env_model:
            cfg = OpenRouterConfig(
                model_name=env_model,
                temperature=cfg.temperature,
                max_tokens=cfg.max_tokens,
                site_url=cfg.site_url,
                site_name=cfg.site_name,
            )
        self._cfg = cfg

        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise RuntimeError("Missing OPENROUTER_API_KEY environment variable.")
        self._api_key = api_key

    def generate(self, *, tool_declarations: list[dict[str, Any]], messages: list[dict[str, Any]]) -> Dict[str, Any]:
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }
        if self._cfg.site_url:
            headers["HTTP-Referer"] = self._cfg.site_url
        if self._cfg.site_name:
            headers["X-OpenRouter-Title"] = self._cfg.site_name

        tools = [
            {
                "type": "function",
                "function": {
                    "name": d["name"],
                    "description": d.get("description", ""),
                    "parameters": d.get("parameters", {}),
                },
            }
            for d in tool_declarations
        ]

        body = {
            "model": self._cfg.model_name,
            "messages": messages,
            "temperature": self._cfg.temperature,
            "max_tokens": self._cfg.max_tokens,
            "tools": tools,
            "tool_choice": "auto",
        }

        r = requests.post(url, headers=headers, json=body, timeout=60, allow_redirects=False)
        if r.status_code >= 400:
            key_len = len(self._api_key.strip())
            auth_present = "Authorization" in headers and bool(headers["Authorization"].strip())
            raise RuntimeError(
                "OpenRouter API error "
                f"{r.status_code}: {r.text} "
                f"(debug: model={self._cfg.model_name!r}, api_key_len={key_len}, auth_header_present={auth_present})"
            )
        return r.json()

    def extract_text(self, response: Dict[str, Any]) -> str:
        try:
            msg = response["choices"][0]["message"]
            content = msg.get("content")
            return (content or "").strip()
        except Exception:
            return ""

    def extract_tool_calls(self, response: Dict[str, Any]) -> list[dict[str, Any]]:
        """
        Normalize tool calls to:
        { id: str, name: str, args: dict }
        """
        try:
            msg = response["choices"][0]["message"]
            tcs = msg.get("tool_calls") or []
        except Exception:
            return []

        out: list[dict[str, Any]] = []
        for tc in tcs:
            try:
                fn = tc.get("function") or {}
                name = fn.get("name")
                args = fn.get("arguments")
                if isinstance(args, str):
                    # arguments is a JSON string in OpenAI format
                    import json

                    args_dict = json.loads(args) if args.strip() else {}
                elif isinstance(args, dict):
                    args_dict = args
                else:
                    args_dict = {}
                out.append({"id": tc.get("id"), "name": name, "args": args_dict})
            except Exception:
                continue
        return [c for c in out if c.get("name")]

    def build_tool_result_messages(self, *, tool_call: dict[str, Any], payload: dict[str, Any]) -> List[dict[str, Any]]:
        # OpenAI-compatible format: role=tool, tool_call_id ties back to the call.
        return [
            {
                "role": "tool",
                "tool_call_id": tool_call.get("id"),
                "content": __import__("json").dumps(payload, ensure_ascii=False),
            }
        ]

