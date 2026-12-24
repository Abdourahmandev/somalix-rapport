from __future__ import annotations

from decimal import Decimal, InvalidOperation
import operator
import re
from typing import Callable

_OPERATORS: dict[str, tuple[int, Callable[[Decimal, Decimal], Decimal]]] = {
    "+": (1, operator.add),
    "-": (1, operator.sub),
    "*": (2, operator.mul),
    "/": (2, operator.truediv),
}


def evaluate(expr: str) -> float:
    """Evaluates an arithmetic expression with +, -, *, /, parentheses,

    unary minus, decimal numbers, and arbitrary spaces, adhering to normal
    operator precedence and left associativity.

    Does NOT use eval/exec/compile/ast.
    Raises ValueError on malformed input.
    """
    if not isinstance(expr, str):
        raise ValueError("Expression must be a string.")

    cleaned_expr = expr.strip()
    if not cleaned_expr:
        raise ValueError("Empty expression.")

    try:
        tokens = _tokenize(cleaned_expr)
        rpn = _shunting_yard(tokens)
        result = _evaluate_rpn(rpn)
        return float(result)
    except (ValueError, ZeroDivisionError) as e:
        raise ValueError(f"Malformed or invalid expression: {e}") from e


def _tokenize(expr: str) -> list[str]:
    """Tokenizes the expression into numbers, operators, and parentheses.

    Handles unary minus and implicit/explicit operator validation.
    """
    token_pattern = re.compile(
        r"(?P<NUMBER>\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)|"
        r"(?P<OPERATOR>[+\-*/])|"
        r"(?P<LPAREN>\()|"
        r"(?P<RPAREN>\))|"
        r"(?P<WHITESPACE>\s+)|"
        r"(?P<INVALID>.)"
    )

    tokens: list[str] = []
    expect_unary = True  # At the start of an expr or after an operator/lparen, a '-' is unary.

    pos = 0
    while pos < len(expr):
        match = token_pattern.match(expr, pos)
        if not match:
            raise ValueError(f"Unexpected character at position {pos}")

        kind = match.lastgroup
        value = match.group(kind)
        pos = match.end()

        if kind == "WHITESPACE":
            continue
        elif kind == "INVALID":
            raise ValueError(f"Invalid character '{value}' at position {pos - 1}")

        if kind == "NUMBER":
            tokens.append(value)
            expect_unary = False
        elif kind == "OPERATOR":
            if value == "-" and expect_unary:
                tokens.append("u-")
            else:
                if expect_unary and value != "-":
                    raise ValueError(f"Unexpected operator '{value}' where operand expected")
                tokens.append(value)
                expect_unary = True
        elif kind == "LPAREN":
            tokens.append(value)
            expect_unary = True
        elif kind == "RPAREN":
            tokens.append(value)
            expect_unary = False

    if expect_unary and tokens and tokens[-1] in _OPERATORS:
        raise ValueError("Expression ends with an operator")

    return tokens


def _shunting_yard(tokens: list[str]) -> list[str]:
    """Converts infix tokens to Reverse Polish Notation (RPN) using

    Edsger Dijkstra's Shunting-Yard algorithm.
    """
    output: list[str] = []
    stack: list[str] = []

    for token in tokens:
        if _is_number(token):
            output.append(token)
        elif token == "u-":
            stack.append(token)
        elif token in _OPERATORS:
            prec, _ = _get_op_props(token)
            while stack and stack[-1] != "(" and (stack[-1] in _OPERATORS or stack[-1] == "u-"):
                top_prec, _ = _get_op_props(stack[-1])
                if top_prec >= prec:
                    output.append(stack.pop())
                else:
                    break
            stack.append(token)
        elif token == "(":
            stack.append(token)
        elif token == ")":
            while stack and stack[-1] != "(":
                output.append(stack.pop())
            if not stack:
                raise ValueError("Mismatched parentheses: missing '('")
            stack.pop()  # Remove '('
        else:
            raise ValueError(f"Unknown token: {token}")

    while stack:
        op = stack.pop()
        if op in ("(", ")"):
            raise ValueError("Mismatched parentheses")
        output.append(op)

    return output


def _evaluate_rpn(rpn: list[str]) -> Decimal:
    """Evaluates an expression in Reverse Polish Notation."""
    stack: list[Decimal] = []

    for token in rpn:
        if _is_number(token):
            try:
                stack.append(Decimal(token))
            except InvalidOperation as e:
                raise ValueError(f"Invalid numeric literal: {token}") from e
        elif token == "u-":
            if not stack:
                raise ValueError("Malformed expression for unary minus")
            val = stack.pop()
            stack.append(-val)
        elif token in _OPERATORS:
            if len(stack) < 2:
                raise ValueError(f"Malformed expression around operator {token}")
            b = stack.pop()
            a = stack.pop()
            _, op_func = _get_op_props(token)
            if token == "/" and b == 0:
                raise ZeroDivisionError("Division by zero")
            try:
                res = op_func(a, b)
                stack.append(res)
            except Exception as e:
                raise ValueError(f"Execution error on '{a} {token} {b}': {e}") from e
        else:
            raise ValueError(f"Unexpected RPN token: {token}")

    if len(stack) != 1:
        raise ValueError("Malformed expression stack state")

    return stack[0]


def _is_number(token: str) -> bool:
    try:
        Decimal(token)
        return True
    except InvalidOperation:
        return False


def _get_op_props(token: str) -> tuple[int, Callable[[Decimal, ...], Decimal]]:
    if token == "u-":
        return 3, lambda x: -x  # Unary minus has highest precedence
    if token in _OPERATORS:
        return _OPERATORS[token]
    raise ValueError(f"Unknown operator: {token}")


# ---- hidden tests ----

import math
def close(a, b): return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
assert close(evaluate("1 + 2 * 3"), 7)
assert close(evaluate("(1 + 2) * 3"), 9)
assert close(evaluate("10 / 4"), 2.5)
assert close(evaluate("2 - 3 - 4"), -5)
assert close(evaluate("8 / 4 / 2"), 1)
assert close(evaluate("-3 + 5"), 2)
assert close(evaluate("-(2 + 3) * 2"), -10)
assert close(evaluate("2 * -3"), -6)
assert close(evaluate(" 3.5 * 2 "), 7)
assert close(evaluate("((((1))))"), 1)
for bad in ["1 +", "(1 + 2", "1 2", "", "* 3", "1 + 2)"]:
    try:
        evaluate(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("no ValueError for " + repr(bad))
src = open(__file__).read()
