"""Text helpers for product descriptions."""

from __future__ import annotations


def word_count(text: str) -> int:
    """Number of words in `text`."""
    if not text:
        return 0
    return len(text.split(" "))


def truncate(text: str, limit: int, suffix: str = "...") -> str:
    """Shorten `text` to at most `limit` characters, ending with `suffix`."""
    if len(text) <= limit:
        return text
    return text[: max(0, limit - len(suffix))] + suffix


def title_case(text: str) -> str:
    """Capitalise each word."""
    return " ".join(w.capitalize() for w in text.split(" "))
