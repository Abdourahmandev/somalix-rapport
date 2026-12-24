from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import List, Union


def evaluate(expr: str) -> float:
    """Evaluates an arithmetic expression with +, -, *, /, parentheses, unary minus,
    decimal numbers, and arbitrary spaces, adhering to normal operator precedence
    and left associativity. Does NOT use eval, exec, compile, or ast.

    Raises ValueError on malformed input. Returns the result as a float.
    """
    if not isinstance(expr, str):
        raise ValueError("Expression must be a string.")

    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("Expression is empty.")

    rpn = _shunting_yard(tokens)
    result = _evaluate_rpn(rpn)
    return float(result)


def _tokenize(expr: str) -> List[Union[str, Decimal]]:
    tokens: List[Union[str, Decimal]] = []
    i = 0
    n = len(expr)
    expect_unary = True  # Start of expression expects a unary operator (or operand)

    while i < n:
        char = expr[i]

        if char.isspace():
            i += 1
            continue

        if char in "+-*/()":
            if char in "+-":
                if expect_unary:
                    op_type = "u+" if char == "+" else "u-"
                    tokens.append(op_type)
                    i += 1
                    continue
            
            tokens.append(char)
            if char in "+-*/(":
                expect_unary = True
            else:
                expect_unary = False
            i += 1
            continue

        if char.isdigit() or char == ".":
            start = i
            has_dot = False
            while i < n and (expr[i].isdigit() or expr[i] == "."):
                if expr[i] == ".":
                    if has_dot:
                        raise ValueError(f"Malformed number with multiple decimal points at index {i}")
                    has_dot = True
                i += 1
            
            num_str = expr[start:i]
            if num_str == ".":
                raise ValueError(f"Invalid standalone decimal point at index {start}")
            
            try:
                num_val = Decimal(num_str)
            except InvalidOperation as e:
                raise ValueError(f"Invalid number format: {num_str}") from e

            tokens.append(num_val)
            expect_unary = False
            continue

        raise ValueError(f"Invalid character '{char}' at index {i}")

    return tokens


def _shunting_yard(tokens: List[Union[str, Decimal]]) -> List[Union[str, Decimal]]:
    precedence = {
        "u+": 3,
        "u-": 3,
        "*": 2,
        "/": 2,
        "+": 1,
        "-": 1,
    }
    right_associative = {"u+", "u-"}

    output_queue: List[Union[str, Decimal]] = []
    operator_stack: List[str] = []

    for token in tokens:
        if isinstance(token, Decimal):
            output_queue.append(token)
        elif token in precedence:
            while operator_stack:
                top = operator_stack[-1]
                if top in precedence:
                    p_token = precedence[token]
                    p_top = precedence[top]
                    if (top not in right_associative and p_token <= p_top) or \
                       (top in right_associative and p_token < p_top):
                        output_queue.append(operator_stack.pop())
                        continue
                break
            operator_stack.append(token)
        elif token == "(":
            operator_stack.append(token)
        elif token == ")":
            while operator_stack and operator_stack[-1] != "(":
                output_queue.append(operator_stack.pop())
            if not operator_stack:
                raise ValueError("Mismatched parentheses: unmatched closing parenthesis.")
            operator_stack.pop()  # Pop '('
        else:
            raise ValueError(f"Unknown token in shunting yard: {token}")

    while operator_stack:
        top = operator_stack.pop()
        if top == "(":
            raise ValueError("Mismatched parentheses: unmatched opening parenthesis.")
        output_queue.append(top)

    return output_queue


def _evaluate_rpn(rpn: List[Union[str, Decimal]]) -> Decimal:
    stack: List[Decimal] = []

    for token in rpn:
        if isinstance(token, Decimal):
            stack.append(token)
        elif token == "u+":
            if not stack:
                raise ValueError("Malformed expression: stack underflow for unary +.")
            pass
        elif token == "u-":
            if not stack:
                raise ValueError("Malformed expression: stack underflow for unary -.")
            val = stack.pop()
            stack.append(-val)
        elif token in ("+", "-", "*", "/"):
            if len(stack) < 2:
                raise ValueError(f"Malformed expression: insufficient operands for operator '{token}'.")
            b = stack.pop()
            a = stack.pop()

            if token == "+":
                stack.append(a + b)
            elif token == "-":
                stack.append(a - b)
            elif token == "*":
                stack.append(a * b)
            elif token == "/":
                if b == 0:
                    raise ValueError("Division by zero.")
                stack.append(a / b)
        else:
            raise ValueError(f"Unknown RPN token: {token}")

    if len(stack) != 1:
        raise ValueError("Malformed expression: unbalanced operands and operators.")

    return stack[0]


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
