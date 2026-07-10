"""
tools/calculator.py – Safe mathematical expression evaluator tool.
Uses Python's ast module to avoid eval() security risks.
"""

import ast
import math
import operator
from typing import Any

from langchain_core.tools import tool
from utils.logger import get_logger

logger = get_logger("tools.calculator")

# ─── Allowed operators ────────────────────────────────────────────────────────
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

# ─── Allowed math functions ───────────────────────────────────────────────────
SAFE_FUNCTIONS = {
    "abs": abs,
    "round": round,
    "sqrt": math.sqrt,
    "log": math.log,
    "log10": math.log10,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "pi": math.pi,
    "e": math.e,
    "ceil": math.ceil,
    "floor": math.floor,
    "factorial": math.factorial,
    "pow": pow,
}


def _eval_node(node: ast.AST) -> Any:
    """Recursively evaluate an AST node safely."""
    if isinstance(node, ast.Constant):
        return node.value

    elif isinstance(node, ast.Name):
        if node.id in SAFE_FUNCTIONS:
            return SAFE_FUNCTIONS[node.id]
        raise ValueError(f"Unknown variable or function: '{node.id}'")

    elif isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in OPERATORS:
            raise ValueError(f"Unsupported operator: {op_type.__name__}")
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        return OPERATORS[op_type](left, right)

    elif isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in OPERATORS:
            raise ValueError(f"Unsupported unary operator: {op_type.__name__}")
        operand = _eval_node(node.operand)
        return OPERATORS[op_type](operand)

    elif isinstance(node, ast.Call):
        func = _eval_node(node.func)
        if not callable(func):
            raise ValueError(f"Not callable: {func}")
        args = [_eval_node(a) for a in node.args]
        return func(*args)

    elif isinstance(node, ast.Attribute):
        obj = _eval_node(node.value)
        return getattr(obj, node.attr)

    else:
        raise ValueError(f"Unsupported expression type: {type(node).__name__}")


def safe_eval(expression: str) -> Any:
    """
    Safely evaluate a mathematical expression string.

    Parameters
    ----------
    expression : str
        A mathematical expression, e.g. "2 ** 10 + sqrt(16)"

    Returns
    -------
    numeric result

    Raises
    ------
    ValueError  if the expression is unsafe or invalid
    """
    # Pre-process: replace ^ with ** (user-friendly)
    expression = expression.replace("^", "**")
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ValueError(f"Invalid mathematical expression: {exc}") from exc

    return _eval_node(tree.body)


@tool
def calculator(expression: str) -> str:
    """
    Evaluate a mathematical expression and return the result.

    Use this tool for any arithmetic, algebra, or mathematical calculation.
    Supports: +, -, *, /, //, %, **, sqrt(), sin(), cos(), tan(),
              log(), ceil(), floor(), factorial(), abs(), round(), pi, e.

    Parameters
    ----------
    expression : str
        Mathematical expression to evaluate, e.g. "sqrt(144) + 2**8"
    """
    logger.info("Calculator invoked with expression: %s", expression)
    try:
        result = safe_eval(expression)
        # Format result: show int if whole number
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        formatted = f"{result:,}" if isinstance(result, (int, float)) else str(result)
        logger.info("Calculator result: %s = %s", expression, formatted)
        return f"✓ {expression} = **{formatted}**"
    except ZeroDivisionError:
        return "❌ Error: Division by zero."
    except ValueError as exc:
        return f"❌ Error: {exc}"
    except Exception as exc:
        logger.error("Calculator unexpected error: %s", exc)
        return f"❌ Unexpected error evaluating expression: {exc}"
