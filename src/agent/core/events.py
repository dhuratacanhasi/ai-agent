from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable, DefaultDict, Dict, List


class EventType(str, Enum):
    AGENT_STEP = "agent_step"
    TOOL_CALLED = "tool_called"
    TOOL_RESULT = "tool_result"
    ERROR = "error"


@dataclass(frozen=True)
class Event:
    type: EventType
    payload: Dict[str, Any]


class EventBus:
    """
    Observer-style event dispatcher.
    Keeps logging/monitoring decoupled from the Agent and tools.
    """

    def __init__(self) -> None:
        self._subs: DefaultDict[EventType, List[Callable[[Event], None]]] = DefaultDict(list)

    def subscribe(self, event_type: EventType, handler: Callable[[Event], None]) -> None:
        self._subs[event_type].append(handler)

    def emit(self, event: Event) -> None:
        for handler in list(self._subs.get(event.type, [])):
            try:
                handler(event)
            except Exception:
                # never let observers crash the agent
                pass

