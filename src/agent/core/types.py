from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal, Mapping, Optional


Role = Literal["user", "model", "tool"]


@dataclass(frozen=True)
class Message:
    role: Role
    content: str
    name: Optional[str] = None  # tool name when role=="tool"


JSONDict = dict[str, Any]
JSONSchema = Mapping[str, Any]

