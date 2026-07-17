"""Calculator tool: safe evaluation of arithmetic expressions.

Uses Python's `ast` module to parse the expression into a syntax tree and
only allows a strict whitelist of numeric operators - no `eval()` of
arbitrary code, no attribute access, no function calls to builtins.
"""

from __future__ import annotations

import ast
import operator
from typing import Any

from research_agent.application.tools.base import BaseTool
from research_agent.domain.exceptions import ToolExecutionError
from research_agent.domain.value_objects import ToolName

_ALLOWED_BINARY_OPERATORS: dict[type, Any] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_ALLOWED_UNARY_OPERATORS: dict[type, Any] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


class CalculatorTool(BaseTool):
    """Evaluates arithmetic expressions safely."""

    name = ToolName.CALCULATOR
    description = (
        "Evaluate a numeric arithmetic expression (supports +, -, *, /, //, %, ** "
        "and parentheses). Use this for any calculation instead of doing math yourself."
    )

    @property
    def parameters_schema(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "A numeric arithmetic expression, e.g. '(120 * 3) / 4'",
                }
            },
            "required": ["expression"],
            "additionalProperties": False,
        }

    async def execute(self, **kwargs: Any) -> str:
        expression = kwargs.get("expression", "")
        if not expression or not isinstance(expression, str):
            raise ToolExecutionError(self.name.value, "Missing 'expression' argument.")
        try:
            tree = ast.parse(expression, mode="eval")
            result = self._eval_node(tree.body)
        except ToolExecutionError:
            raise
        except (SyntaxError, ZeroDivisionError, TypeError, ValueError) as exc:
            raise ToolExecutionError(self.name.value, f"Invalid expression: {exc}") from exc
        return f"{expression} = {result}"

    def _eval_node(self, node: ast.AST) -> float:
        if isinstance(node, ast.Constant):
            if isinstance(node.value, int | float):
                return node.value
            raise ToolExecutionError(self.name.value, "Only numeric constants are allowed.")
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINARY_OPERATORS:
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            return _ALLOWED_BINARY_OPERATORS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY_OPERATORS:
            operand = self._eval_node(node.operand)
            return _ALLOWED_UNARY_OPERATORS[type(node.op)](operand)
        raise ToolExecutionError(self.name.value, "Expression contains disallowed syntax.")
