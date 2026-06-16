from __future__ import annotations

import ast

ALLOWED_IMPORTS = {
    "json",
    "math",
    "statistics",
    "numpy",
    "pandas",
    "polars",
    "plotly",
    "scipy",
    "sklearn",
    "statsmodels",
}
BLOCKED_CALLS = {"eval", "exec", "compile", "open", "__import__", "input"}


def validate_python_code(code: str) -> None:
    tree = ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                if root not in ALLOWED_IMPORTS:
                    raise ValueError(f"Import blocked: {alias.name}")
        if isinstance(node, ast.ImportFrom):
            root = (node.module or "").split(".")[0]
            if root not in ALLOWED_IMPORTS:
                raise ValueError(f"Import blocked: {node.module}")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in BLOCKED_CALLS:
            raise ValueError(f"Call blocked: {node.func.id}")
