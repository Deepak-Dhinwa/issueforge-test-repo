from shopkit import storage
from shopkit.cart import Cart
from shopkit.orders import OrderBook


def test_round_trip(tmp_path, inventory):
    book = OrderBook()
    cart = Cart()
    cart.add_product(inventory.get("MUG"), 2)
    cart.apply_coupon("SAVE10")
    book.checkout(cart, inventory)
    book.advance(1)

    path = tmp_path / "shop.json"
    storage.save(path, inventory, book)
    inv2, book2 = storage.load(path)

    assert inv2.get("MUG").stock == 18
    order = book2.get(1)
    assert order.status == "paid"
    assert order.coupon == "SAVE10"
    assert order.lines[0].qty == 2
    assert order.total == book.get(1).total
    assert not (tmp_path / "shop.tmp").exists()
