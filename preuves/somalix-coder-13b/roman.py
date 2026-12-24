from __future__ import annotations


def roman_to_int(s: str) -> int:
    """Converts a valid Roman numeral (I..MMMCMXCIX) to an integer.

    Enforces strict validation of standard Roman numeral construction.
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

    if not isinstance(s, str) or not s:
        raise ValueError("Input must be a non-empty string.")

    total = 0
    prev_value = 0

    for char in reversed(s):
        if char not in roman_map:
            raise ValueError(f"Invalid Roman numeral character: '{char}'")

        curr_value = roman_map[char]

        if curr_value < prev_value:
            total -= curr_value
        else:
            total += curr_value
            prev_value = curr_value

    return total


# ---- hidden tests ----

assert roman_to_int("III") == 3
assert roman_to_int("LVIII") == 58
assert roman_to_int("MCMXCIV") == 1994
assert roman_to_int("MMMCMXCIX") == 3999
assert roman_to_int("XLIV") == 44
