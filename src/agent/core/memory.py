from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Optional

from .types import Message


@dataclass(frozen=True)
class MemoryConfig:
    max_turns: int = 50  # user+model pairs (approx)


class MemoryManager:
    """
    Stores conversation history for the session.
    SRP: only memory concerns live here.
    """

    def __init__(self, config: Optional[MemoryConfig] = None) -> None:
        self._cfg = config or MemoryConfig()
        self._messages: List[Message] = []

    def add(self, msg: Message) -> None:
        self._messages.append(msg)
        self._trim()

    def extend(self, msgs: Iterable[Message]) -> None:
        self._messages.extend(list(msgs))
        self._trim()

    def all(self) -> list[Message]:
        return list(self._messages)

    def clear(self) -> None:
        self._messages.clear()

    def _trim(self) -> None:
        # Keep last N "turns" worth of messages (simple heuristic).
        # We approximate by limiting total message count.
        max_msgs = max(10, self._cfg.max_turns * 3)
        if len(self._messages) > max_msgs:
            self._messages = self._messages[-max_msgs:]

