from __future__ import annotations

import os

from src.agent.core import Agent, EventBus, GeminiLLMClient, MemoryManager, OpenRouterClient, ToolRegistry
from src.agent.tools import (
    CalculatorTool,
    HackerNewsTopTool,
    ReadFileTool,
    TimeNowTool,
    WeatherTool,
)


def build_agent() -> Agent:
    registry = ToolRegistry()

    # Register tools (Strategy via BaseTool interface; Registry pattern).
    registry.register(CalculatorTool())
    registry.register(TimeNowTool())
    registry.register(WeatherTool())
    registry.register(ReadFileTool(base_dir=os.getcwd()))
    registry.register(HackerNewsTopTool())

    memory = MemoryManager()
    events = EventBus()

    # Prefer Gemini if available; fallback to OpenRouter.
    if os.getenv("GEMINI_API_KEY"):
        llm = GeminiLLMClient()
    elif os.getenv("OPENROUTER_API_KEY"):
        llm = OpenRouterClient()
    else:
        raise RuntimeError("Missing GEMINI_API_KEY or OPENROUTER_API_KEY.")

    return Agent(llm=llm, registry=registry, memory=memory, events=events)

