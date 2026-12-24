from __future__ import annotations


def edit_distance(a: str, b: str) -> int:
    """Computes the Levenshtein distance between two strings using an optimized
    space-efficient O(min(m, n)) dynamic programming approach with two rows.
    Handles strings of 2000+ characters well within sub-second thresholds.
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

    # Initialize the previous row with distances from an empty string
    prev_row = list(range(m + 1))
    curr_row = [0] * (m + 1)

    for j in range(1, n + 1):
        curr_row[0] = j
        b_char = b[j - 1]

        for i in range(1, m + 1):
            cost = 0 if a[i - 1] == b_char else 1
            curr_row[i] = min(
                prev_row[i] + 1,  # Deletion
                curr_row[i - 1] + 1,  # Insertion
                prev_row[i - 1] + cost,  # Substitution
            )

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
