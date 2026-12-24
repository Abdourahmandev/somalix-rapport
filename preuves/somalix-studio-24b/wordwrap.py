from __future__ import annotations


def wrap(text: str, width: int) -> list[str]:
    """Greedily wraps text into lines of at most `width` characters.

    Rules:
    - Words are separated by any whitespace; collapse whitespace.
    - Never break a word unless the word itself is longer than width, in which
      case split it into chunks of exactly width characters (last chunk may be
      shorter).
    - Those chunks may share a line with following words when they fit.
    - Lines have no leading/trailing spaces.
    - Empty or whitespace-only text returns [].
    """
    if width <= 0:
        raise ValueError("width must be a positive integer")

    # Split text by any whitespace and filter out empty tokens
    raw_tokens = text.split()
    if not raw_tokens:
        return []

    words: list[str] = []
    for token in raw_tokens:
        if len(token) <= width:
            words.append(token)
        else:
            # Split long word into chunks of exactly width characters (last may be shorter)
            for i in range(0, len(token), width):
                words.append(token[i : i + width])

    lines: list[str] = []
    current_line_words: list[str] = []
    current_line_length = 0

    for word in words:
        word_len = len(word)
        # Calculate length if we add this word to the current line
        # If line is empty, length is word_len. Otherwise, length + 1 (for space) + word_len
        extra = 0 if not current_line_words else 1
        new_length = current_line_length + extra + word_len

        if new_length <= width:
            current_line_words.append(word)
            current_line_length = new_length
        else:
            if current_line_words:
                lines.append(" ".join(current_line_words))
            current_line_words = [word]
            current_line_length = word_len

    if current_line_words:
        lines.append(" ".join(current_line_words))

    return lines


# ---- hidden tests ----

assert wrap("The quick brown fox jumps over the lazy dog", 10) == ["The quick", "brown fox", "jumps over", "the lazy", "dog"]
assert wrap("   hello    world  ", 20) == ["hello world"]
assert wrap("", 5) == [] and wrap("   ", 5) == []
assert wrap("abcdefghij", 4) == ["abcd", "efgh", "ij"]
assert wrap("abcdefghij k", 4) == ["abcd", "efgh", "ij k"]
assert wrap("a b c", 1) == ["a", "b", "c"]
assert wrap("hi\nthere\tyou", 8) == ["hi there", "you"]
