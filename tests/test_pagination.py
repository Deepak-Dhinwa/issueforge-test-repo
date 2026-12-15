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


def test_page_count_rounds_up():
    assert page_count(25, 10) == 3
    assert page_count(5, 10) == 1
    assert page_count(10, 10) == 1
    assert page_count(11, 10) == 2
    assert page_count(0, 10) == 0


def test_paginate_partial_last_page():
    assert paginate(list(range(25)), 3, 10) == [20, 21, 22, 23, 24]
    assert paginate(list(range(5)), 1, 10) == list(range(5))


def test_page_4_of_25_is_out_of_range():
    with pytest.raises(ValueError):
        paginate(list(range(25)), 4, 10)
