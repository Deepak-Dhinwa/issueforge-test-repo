import pytest

from shopkit.cart import Cart


def test_subtotal_and_total_with_tax():
    cart = Cart()
    cart.add("mug", 10.00, qty=2)
    cart.add("tea", 5.00)
    assert cart.subtotal() == 25.00
    assert cart.total() == 27.00          # 25 + 8% tax


def test_adding_the_same_item_twice_increases_qty():
    cart = Cart()
    cart.add("mug", 10.00)
    cart.add("mug", 10.00)
    assert len(cart.items) == 1
    assert cart.items[0].qty == 2


def test_percent_coupon():
    cart = Cart()
    cart.add("lamp", 40.00)
    cart.apply_coupon("SAVE10")
    assert cart.discount() == 4.00
    assert cart.total() == 38.88          # (40 - 4) * 1.08


def test_flat_coupon():
    cart = Cart()
    cart.add("lamp", 40.00)
    cart.apply_coupon("FLAT5")
    assert cart.total() == 37.80          # (40 - 5) * 1.08


def test_flat_coupon_cannot_make_total_negative():
    cart = Cart()
    cart.add("Sticker", 3.00, 1)
    cart.apply_coupon("FLAT5")
    assert cart.discount() == 3.00
    assert cart.tax() == 0.0
    assert cart.total() == 0.0


def test_unknown_coupon_is_rejected():
    with pytest.raises(KeyError):
        Cart().apply_coupon("FREE")


def test_negative_price_is_rejected():
    with pytest.raises(ValueError):
        Cart().add("mug", -1)
