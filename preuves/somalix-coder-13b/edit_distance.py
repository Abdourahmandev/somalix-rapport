from __future__ import annotations


def edit_distance(a: str, b: str) -> int:
    """Computes the Levenshtein distance between two strings using O(min(m, n)) space

    complexity, optimized to easily handle 2000+ character strings in well under 3 seconds.
    """
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)

    # Ensure 'a' is the shorter string to minimize space complexity (O(min(m, n)))
    if len(a) > len(b):
        a, b = b, a

    m, n = len(a), len(b)

    # Previous and current rows for dynamic programming
    prev_row = list(range(m + 1))
    curr_row = [0] * (m + 1)

    for j in range(1, n + 1):
        curr_row[0] = j
        b_char = b[j - 1]

        for i in range(1, m + 1):
            # Cost is 0 if characters match, 1 for substitution
            cost = 0 if a[i - 1] == b_char else 1

            deletion = prev_row[i] + 1
            insertion = curr_row[i - 1] + 1
            substitution = prev_row[i - 1] + cost

            curr_row[i] = min(deletion, insertion, substitution)

        # Swap rows for the next iteration
        prev_row, curr_row = curr_row, prev_row

    return prev_row[m]


# ---- hidden tests ----

assert edit_distance("kitten", "sitting") == 3
assert edit_distance("", "abc") == 3
assert edit_distance("abc", "abc") == 0
assert edit_distance("flaw", "lawn") == 2
assert edit_distance("intention", "execution") == 5
import random, time
random.seed(2)
a = "".join(random.choice("ab") for _ in range(2000)); b = "".join(random.choice("ab") for _ in range(2000))
t = time.time(); edit_distance(a, b)
assert time.time() - t < 3, "too slow"
