from __future__ import annotations


def roman_to_int(s: str) -> int:
    """Converts a valid Roman numeral (I..MMMCMXCIX) to its integer equivalent.

    Args:
        s: A valid Roman numeral string.

    Returns:
        The integer value of the Roman numeral.
    """
    roman_map: dict[str, int] = {
        "I": 1,
        "V": 5,
        "X": 10,
        "L": 50,
        "C": 100,
        "D": 500,
        "M": 1000,
    }

    total = 0
    n = len(s)

    for i in range(n):
        current_value = roman_map[s[i]]
        if i + 1 < n and current_value < roman_map[s[i + 1]]:
            total -= current_value
        else:
            total += current_value

    return total


# ---- hidden tests ----

assert roman_to_int("III") == 3
assert roman_to_int("LVIII") == 58
assert roman_to_int("MCMXCIV") == 1994
assert roman_to_int("MMMCMXCIX") == 3999
assert roman_to_int("XLIV") == 44
