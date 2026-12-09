
import ast
import operator
from pathlib import Path

from langchain_core.tools import tool

from schemas import (
    CalculatorInput,
    ReadFileInput,
    TextSearchInput,
)


# ---------- CALCULATOR ----------

_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def _calculate(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(
            node.value, (int, float)
        ):
            raise ValueError("Only numeric values are allowed")
        return node.value

    if isinstance(node, ast.BinOp):
        op = _OPERATORS.get(type(node.op))
        if op is None:
            raise ValueError("Unsupported operator")

        left = _calculate(node.left)
        right = _calculate(node.right)

        if isinstance(node.op, ast.Pow) and abs(right) > 10:
            raise ValueError("Exponent is too large")

        result = op(left, right)

        if abs(result) > 1e100:
            raise ValueError("Result is too large")

        return result

    if isinstance(node, ast.UnaryOp):
        op = _OPERATORS.get(type(node.op))
        if op is None:
            raise ValueError("Unsupported operator")
        return op(_calculate(node.operand))

    raise ValueError("Unsupported expression")


@tool(args_schema=CalculatorInput)
def calculator(expression: str) -> str:
    """Calculate a mathematical expression."""

    try:
        tree = ast.parse(expression, mode="eval")
        result = _calculate(tree.body)
        return str(result)
    except Exception as error:
        return f"Calculation error: {error}"


# ---------- READ LOCAL FILE ----------

DATA_DIR = Path(__file__).parent / "data"


@tool(args_schema=ReadFileInput)
def read_local_file(filename: str) -> str:
    """Read a text file from the project's data directory."""

    try:
        base_dir = DATA_DIR.resolve()
        file_path = (base_dir / filename).resolve()

        if not file_path.is_relative_to(base_dir):
            return "Error: access outside data directory is forbidden"

        if not file_path.is_file():
            return f"Error: file not found: {filename}"

        return file_path.read_text(encoding="utf-8")

    except Exception as error:
        return f"File reading error: {error}"


# ---------- TEXT SEARCH ----------

@tool(args_schema=TextSearchInput)
def text_search(query: str, text: str) -> str:
    """Find occurrences of a query inside a text."""

    if not query.strip():
        return "Error: search query cannot be empty"

    positions = []
    start = 0

    while True:
        position = text.lower().find(query.lower(), start)

        if position == -1:
            break

        positions.append(position)
        start = position + 1

    if not positions:
        return "No matches found"

    return (
        f"Found {len(positions)} matches. "
        f"Character positions: {positions}"
    )


# ---------- TOOL REGISTRY ----------

tools = [
    calculator,
    read_local_file,
    text_search,
]

tools_by_name = {
    tool.name: tool
    for tool in tools
}
