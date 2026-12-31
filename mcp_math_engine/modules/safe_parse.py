"""Strict AST allow-list validator for SymPy expression parsing."""
from __future__ import annotations

import ast
from typing import Iterable

from .._lazy import sympy as sp

_ALLOWED_BINOPS = (
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.FloorDiv,
    ast.Mod,
    ast.Pow,
)
_ALLOWED_UNARYOPS = (ast.UAdd, ast.USub)
_MAX_EXPRESSION_LENGTH = 4096


def validate_math_expression(
    expression: str,
    allowed_names: Iterable[str],
    allowed_callables: Iterable[str],
) -> None:
    """Validate a math expression against a strict AST allow-list before parse_expr."""
    if not isinstance(expression, str) or not expression.strip():
        raise ValueError("Expression must be a non-empty string")
    if len(expression) > _MAX_EXPRESSION_LENGTH:
        raise ValueError("Expression exceeds maximum allowed length")
    if "_" in expression:
        raise ValueError("Underscores are not permitted in math expressions")
    if any(ch in expression for ch in ("'", '"', "[", "]", "{", "}")):
        raise ValueError("Quotes and brackets are not permitted in math expressions")

    ast_ready = expression.replace("^", "**")
    try:
        tree = ast.parse(ast_ready, mode="eval")
    except SyntaxError as exc:
        raise ValueError(f"Invalid math expression syntax: {exc.msg}") from exc

    names_set = set(allowed_names)
    callables_set = set(allowed_callables)

    for node in ast.walk(tree):
        if isinstance(node, (ast.Expression, ast.Load) + _ALLOWED_BINOPS + _ALLOWED_UNARYOPS):
            continue
        if isinstance(node, ast.BinOp):
            if not isinstance(node.op, _ALLOWED_BINOPS):
                raise ValueError(f"Unsupported binary operator: {type(node.op).__name__}")
            continue
        if isinstance(node, ast.UnaryOp):
            if not isinstance(node.op, _ALLOWED_UNARYOPS):
                raise ValueError(f"Unsupported unary operator: {type(node.op).__name__}")
            continue
        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
                raise ValueError("Only numeric constants are permitted")
            continue
        if isinstance(node, ast.Name):
            if node.id not in names_set:
                raise ValueError(f"Unknown or disallowed identifier: {node.id}")
            continue
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in callables_set:
                raise ValueError("Disallowed function call")
            if node.keywords:
                raise ValueError("Keyword arguments are not permitted")
            continue
        raise ValueError(f"Disallowed expression construct: {type(node).__name__}")


def safe_parse_expr(
    expression: str,
    local_dict: dict[str, object],
    allowed_callables: Iterable[str],
    use_rationalize: bool = False,
):
    """Validate an expression with AST allow-listing, then parse via SymPy."""
    validate_math_expression(
        expression,
        allowed_names=local_dict.keys(),
        allowed_callables=allowed_callables,
    )
    # Imported here so a rejected expression, or a server that never parses one, does not load SymPy.
    from sympy.parsing.sympy_parser import (
        convert_xor,
        implicit_multiplication_application,
        parse_expr,
        rationalize,
        standard_transformations,
    )

    safe_globals = {
        "__builtins__": {},
        "Integer": sp.Integer,
        "Float": sp.Float,
        "Rational": sp.Rational,
        "Symbol": sp.Symbol,
    }
    transforms = standard_transformations + (
        implicit_multiplication_application,
        convert_xor,
    )
    if use_rationalize:
        transforms = transforms + (rationalize,)
    return parse_expr(
        expression,
        local_dict=local_dict,
        global_dict=safe_globals,
        transformations=transforms,
        evaluate=True,
    )
