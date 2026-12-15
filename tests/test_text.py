from shopkit.text import title_case, truncate, word_count


def test_word_count():
    assert word_count("a red ceramic mug") == 4
    assert word_count("") == 0


def test_truncate():
    assert truncate("short", 10) == "short"
    assert truncate("a very long description", 10) == "a very ..."


def test_title_case():
    assert title_case("red ceramic mug") == "Red Ceramic Mug"
