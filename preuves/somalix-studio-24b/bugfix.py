from __future__ import annotations

import re


def top_k_words(text: str, k: int) -> list[str]:
    """Returns the k most frequent words of text (case-insensitive, words are

    runs of letters a-z), most frequent first, ties broken alphabetically.
    """
    words = re.findall(r"[a-z]+", text.lower())
    counts: dict[str, int] = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1

    # Sort primarily by frequency descending (-counts[w]),
    # secondarily by word ascending (w).
    sorted_words = sorted(counts.keys(), key=lambda w: (-counts[w], w))
    return sorted_words[:k]


# ---- hidden tests ----

assert top_k_words("the cat and the hat and the bat", 2) == ["the", "and"]
assert top_k_words("B a b A c", 2) == ["a", "b"]
assert top_k_words("x y z", 5) == ["x", "y", "z"]
assert top_k_words("", 3) == []
assert top_k_words("It's it, IT! its", 1) == ["it"]
