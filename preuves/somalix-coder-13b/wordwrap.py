from __future__ import annotations


def wrap(text: str, width: int) -> list[str]:
    """Greedily wraps text into lines of at most `width` characters.

    - Words are separated by any whitespace; whitespace is collapsed.
    - Never breaks a word unless the word itself is longer than `width`.
    - Words longer than `width` are split into chunks of exactly `width` characters
      (the last chunk may be shorter), and those chunks may share a line with
      following words when they fit.
    - Lines have no leading/trailing spaces.
    - Empty or whitespace-only text returns [].
    """
    if width <= 0:
        raise ValueError("width must be a positive integer")

    # Split text by arbitrary whitespace and filter out empty segments
    raw_words = text.split()
    if not raw_words:
        return []

    # Process words: break any word longer than width into chunks of `width`
    words: list[str] = []
    for word in raw_words:
        if len(word) <= width:
            words.append(word)
        else:
            for i in range(0, len(word), width):
                words.append(word[i : i + width])

    lines: list[str] = []
    current_line: list[str] = []
    current_length = 0

    for word in words:
        word_len = len(word)
        # Calculate length if we add this word to the current line.
        # If current_line is not empty, we need 1 space separator.
        extra = 1 if current_line else 0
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
