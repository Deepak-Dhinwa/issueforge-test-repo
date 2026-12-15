import pytest

from shopkit.pagination import page_count, paginate


def test_page_count():
    assert page_count(20, 10) == 2


def test_paginate_first_and_second_page():
    items = list(range(20))
    assert paginate(items, 1, 10) == list(range(10))
    assert paginate(items, 2, 10) == list(range(10, 20))


def test_page_out_of_range():
    with pytest.raises(ValueError):
        paginate(list(range(20)), 3, 10)
