from __future__ import annotations

import os
import sys

from bootstrap import build_agent
from src.agent.core import EventType


def main() -> int:
    if not os.getenv("GEMINI_API_KEY") and not os.getenv("OPENROUTER_API_KEY"):
        print("Missing GEMINI_API_KEY or OPENROUTER_API_KEY. Set one and restart the terminal.")
        return 1

    agent = build_agent()

    # Optional: basic logging via observer.
    def _log(ev):
        if ev.type == EventType.TOOL_CALLED:
            print(f"[tool] {ev.payload.get('name')} args={ev.payload.get('args')}")
        elif ev.type == EventType.ERROR:
            print(f"[error] {ev.payload.get('where')}: {ev.payload.get('error')}")

    agent.events.subscribe(EventType.TOOL_CALLED, _log)
    agent.events.subscribe(EventType.ERROR, _log)

    print("Gemini Personal Assistant Agent")
    print("Commands: /exit, /clear")
    while True:
        try:
            user = input("\nYou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            return 0

        if not user:
            continue
        if user.lower() in ("/exit", "exit", "quit", "/quit"):
            print("Bye.")
            return 0
        if user.lower() == "/clear":
            # rebuild for clean memory
            agent = build_agent()
            agent.events.subscribe(EventType.TOOL_CALLED, _log)
            agent.events.subscribe(EventType.ERROR, _log)
            print("Memory cleared.")
            continue

        answer = agent.run_turn(user)
        print(f"\nAgent> {answer}")


if __name__ == "__main__":
    raise SystemExit(main())

