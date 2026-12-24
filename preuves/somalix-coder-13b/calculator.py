from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Iterator


def tokenize(expr: str) -> list[tuple[str, str]]:
    """
    Tokenizes an arithmetic expression into a list of (type, value) tuples.
    Types: NUMBER, OP, LPAREN, RPAREN
    """
    tokens: list[tuple[str, str]] = []
    i = 0
    n = len(expr)
    
    while i < n:
        char = expr[i]
        
        if char.isspace():
            i += 1
            continue
            
        if char in "+-*/()":
            tokens.append(("OP" if char in "+-*/" else ("LPAREN" if char == "(" else "RPAREN"), char))
            i += 1
            continue
            
        if char.isdigit() or char == '.':
            start = i
            has_dot = False
            while i < n and (expr[i].isdigit() or expr[i] == '.'):
                if expr[i] == '.':
                    if has_dot:
                        raise ValueError(f"Malformed number with multiple decimal points at index {i}")
                    has_dot = True
                i += 1
            num_str = expr[start:i]
            if num_str == '.':
                raise ValueError(f"Malformed lone decimal point at index {start}")
            tokens.append(("NUMBER", num_str))
            continue
            
        raise ValueError(f"Invalid character '{char}' at index {i}")
        
    return tokens


def preprocess_unary(tokens: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """
    Resolves unary plus and minus operators by converting them into explicit tokens
    or adjusting number signs.
    """
    processed: list[tuple[str, str]] = []
    expect_operand = True  # At the start or after an operator/lparen, a sign is unary
    
    for t_type, t_val in tokens:
        if t_type == "LPAREN":
            processed.append((t_type, t_val))
            expect_operand = True
        elif t_type == "RPAREN":
            processed.append((t_type, t_val))
            expect_operand = False
        elif t_type == "OP":
            if t_val in "+-":
                if expect_operand:
                    # Unary operator
                    if t_val == "-":
                        processed.append(("UNARY_MINUS", "-"))
                    # Unary plus can be ignored
                else:
                    processed.append((t_type, t_val))
                    expect_operand = True
            else:
                # Binary operators * / cannot be unary
                if expect_operand:
                    raise ValueError(f"Unexpected binary operator '{t_val}' where operand was expected")
                processed.append((t_type, t_val))
                expect_operand = True
        elif t_type == "NUMBER":
            if not expect_operand:
                raise ValueError(f"Unexpected number '{t_val}' where operator was expected")
            processed.append((t_type, t_val))
            expect_operand = False
            
    if expect_operand and processed and processed[-1][0] in ("OP", "UNARY_MINUS"):
        raise ValueError("Expression ends with a dangling operator")
        
    return processed


def parse_expression(tokens: list[tuple[str, str]]) -> float:
    """
    Parses and evaluates the token stream using Pratt parsing / recursive descent
    with standard operator precedence:
    Level 1: + -
    Level 2: * /
    Level 3: Unary minus, Parentheses
    """
    iterator = iter(tokens)
    current_token: tuple[str, str] | None = None

    def advance() -> None:
        nonlocal current_token
        try:
            current_token = next(iterator)
        except StopIteration:
            current_token = None

    advance()

    def parse_primary() -> Decimal:
        nonlocal current_token
        if current_token is None:
            raise ValueError("Unexpected end of expression while expecting a primary")
            
        t_type, t_val = current_token
        
        if t_type == "NUMBER":
            advance()
            try:
                return Decimal(t_val)
            except InvalidOperation as e:
                raise ValueError(f"Invalid decimal number: {t_val}") from e
                
        elif t_type == "UNARY_MINUS":
            advance()
            val = parse_primary()
            return -val
            
        elif t_type == "LPAREN":
            advance()
            val = parse_additive()
            if current_token is None or current_token != ("RPAREN", ")"):
                raise ValueError("Missing closing parenthesis")
            advance()
            return val
            
        elif t_type == "OP" and t_val in "+-":
            raise ValueError(f"Unexpected operator '{t_val}'")
            
        raise ValueError(f"Unexpected token '{t_val}' of type '{t_type}'")

    def parse_multiplicative() -> Decimal:
        nonlocal current_token
        left = parse_primary()
        
        while current_token is not None and current_token[0] == "OP" and current_token[1] in "*/":
            op = current_token[1]
            advance()
            right = parse_primary()
            if op == "*":
                left = left * right
            elif op == "/":
                if right == 0:
                    raise ValueError("Division by zero")
                left = left / right
        return left

    def parse_additive() -> Decimal:
        nonlocal current_token
        left = parse_multiplicative()
        
        while current_token is not None and current_token[0] == "OP" and current_token[1] in "+-":
            op = current_token[1]
            advance()
            right = parse_multiplicative()
            if op == "+":
                left = left + right
            elif op == "-":
                left = left - right
        return left

    result = parse_additive()
    
    if current_token is not None:
        raise ValueError(f"Unexpected trailing token '{current_token[1]}'")
        
    return float(result)


def evaluate(expr: str) -> float:
    """
    Evaluates an arithmetic expression with + - * /, parentheses, unary minus,
    decimal numbers and arbitrary spaces, with normal operator precedence and
    left associativity.
    Raises ValueError on malformed input.
    """
    if not isinstance(expr, str):
        raise ValueError("Expression must be a string")
        
    if not expr.strip():
        raise ValueError("Empty expression")
        
    raw_tokens = tokenize(expr)
    if not raw_tokens:
        raise ValueError("Empty expression after tokenization")
        
    processed_tokens = preprocess_unary(raw_tokens)
    return parse_expression(processed_tokens)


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
