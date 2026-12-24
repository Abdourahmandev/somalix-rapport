from __future__ import annotations


def is_palindrome(s: str) -> bool:
    """Returns True if s is a palindrome when ignoring case and every non-alphanumeric character."""
    cleaned = "".join(ch.lower() for ch in s if ch.isalnum())
    return cleaned == cleaned[::-1]


# ---- hidden tests ----

assert is_palindrome("A man, a plan, a canal: Panama")
assert not is_palindrome("race a car")
assert is_palindrome("")
assert is_palindrome(".,!")
assert is_palindrome("No 'x' in Nixon")
assert not is_palindrome("ab")
