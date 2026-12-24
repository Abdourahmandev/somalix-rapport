from __future__ import annotations


def wrap(text: str, width: int) -> list[str]:
    """Greedily wraps text into lines of at most `width` characters.

    - Words are separated by any whitespace; whitespace is collapsed.
    - Never breaks a word unless the word itself is longer than width, in which case
      it is split into chunks of exactly width characters (last chunk may be shorter),
      and those chunks may share a line with following words when they fit.
    - Lines have no leading/trailing spaces.
    - Empty or whitespace-only text returns [].
    """
    if width <= 0:
        raise ValueError("Width must be a positive integer.")

    tokens = text.split()
    if not tokens:
        return []

    processed_words: list[str] = []
    for token in tokens:
        if len(token) <= width:
            processed_words.append(token)
        else:
            for i in range(0, len(token), width):
                processed_words.append(token[i : i + width])

    lines: list[str] = []
    current_line: list[str] = []
    current_length = 0

    for word in processed_words:
        word_len = len(word)
        extra = 0 if not current_line else 1
        if current_length + extra + word_len <= width:
            current_line.append(word)
            current_length += extra + word_len
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]
            current_length = word_len

    if current_line:
        lines.append(" ".join(current_line))

    return lines


# ---- hidden tests ----

assert wrap("The quick brown fox jumps over the lazy dog", 10) == ["The quick", "brown fox", "jumps over", "the lazy", "dog"]
assert wrap("   hello    world  ", 20) == ["hello world"]
assert wrap("", 5) == [] and wrap("   ", 5) == []
assert wrap("abcdefghij", 4) == ["abcd", "efgh", "ij"]
assert wrap("abcdefghij k", 4) == ["abcd", "efgh", "ij k"]
assert wrap("a b c", 1) == ["a", "b", "c"]
assert wrap("hi\nthere\tyou", 8) == ["hi there", "you"]
