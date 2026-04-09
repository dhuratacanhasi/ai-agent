"""
Architecture template (Assignment-aligned)

Components (SRP):
- BaseTool:     src/agent/core/tools.py
- ToolRegistry: src/agent/core/registry.py
- MemoryManager:src/agent/core/memory.py
- Agent:        src/agent/core/agent.py   (ReAct loop)

Tools live in:  src/agent/tools/

Entry points:
- CLI:          cli.py
- Web UI:       web_app.py (optional demo)
"""

from bootstrap import build_agent


def demo() -> None:
    agent = build_agent()
    print(agent.run_turn("What time is it in Europe/Belgrade?"))


if __name__ == "__main__":
    demo()

