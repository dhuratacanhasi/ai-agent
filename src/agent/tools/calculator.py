from __future__ import annotations

import ast
import operator as op
from typing import Any, Mapping

from ..core.tools import BaseTool, ToolError
from ..core.types import JSONDict, JSONSchema


_OPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.FloorDiv: op.floordiv,
    ast.Mod: op.mod,
    ast.Pow: op.pow,
    ast.USub: op.neg,
    ast.UAdd: op.pos,
}


def _eval(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.left), _eval(node.right))
    raise ToolError("Unsupported expression. Use numbers and + - * / // % ** ( ).")


class CalculatorTool(BaseTool):
    @property
    def name(self) -> str:
        return "calculator"

    @property
    def description(self) -> str:
        return "Evaluate a basic arithmetic expression safely."

    def get_declaration(self) -> JSONSchema:
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Arithmetic expression, e.g. (12*7)+5",
                    }
                },
                "required": ["expression"],
            },
        }

    def execute(self, arguments: Mapping[str, Any]) -> JSONDict:
        expr = str(arguments.get("expression", "")).strip()
        if not expr:
            raise ToolError("Missing 'expression'.")
        try:
            parsed = ast.parse(expr, mode="eval")
            value = _eval(parsed.body)  # type: ignore[attr-defined]
        except ToolError:
            raise
        except Exception as e:
            raise ToolError(f"Invalid expression: {e}")
        return {"expression": expr, "value": value}

