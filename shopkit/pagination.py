"""Pagination for product listings."""

from __future__ import annotations

from typing import Sequence, TypeVar

T = TypeVar("T")


def page_count(total_items: int, per_page: int) -> int:
    """How many pages `total_items` fill at `per_page` items each."""
    if per_page < 1:
        raise ValueError("per_page must be at least 1")
    return (total_items + per_page - 1) // per_page


def paginate(items: Sequence[T], page: int, per_page: int = 10) -> list[T]:
    """The items on `page` (1-based)."""
    pages = page_count(len(items), per_page)
    if page < 1 or page > pages:
        raise ValueError(f"page {page} out of range (1..{pages})")
    start = (page - 1) * per_page
    return list(items[start:start + per_page])
