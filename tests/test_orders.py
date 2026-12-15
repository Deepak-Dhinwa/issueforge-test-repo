import pytest

from shopkit.cart import Cart
from shopkit.errors import EmptyCart, InvalidTransition, OutOfStock
from shopkit.orders import OrderBook


def _cart(inventory, **items):
    cart = Cart()
    for sku, qty in items.items():
        cart.add_product(inventory.get(sku), qty)
    return cart


def test_checkout_reserves_stock_and_records_totals(inventory):
    book = OrderBook()
    order = book.checkout(_cart(inventory, MUG=2, TEA=1), inventory)
    assert order.id == 1
    assert order.subtotal == 25.00
    assert order.total == 27.00
    assert inventory.get("MUG").stock == 18
    assert inventory.get("TEA").stock == 49


def test_checkout_is_all_or_nothing(inventory):
    book = OrderBook()
    with pytest.raises(OutOfStock):
        book.checkout(_cart(inventory, MUG=1, LAMP=5), inventory)
    assert inventory.get("MUG").stock == 20
    assert book.all() == []


def test_empty_cart(inventory):
    with pytest.raises(EmptyCart):
        OrderBook().checkout(Cart(), inventory)


def test_lifecycle(inventory):
    book = OrderBook()
    order = book.checkout(_cart(inventory, TEA=1), inventory)
    assert book.advance(order.id).status == "paid"
    assert book.advance(order.id).status == "shipped"
    assert book.advance(order.id).status == "delivered"
    with pytest.raises(InvalidTransition):
        book.advance(order.id)


def test_cancel_puts_single_items_back(inventory):
    book = OrderBook()
    order = book.checkout(_cart(inventory, LAMP=1), inventory)
    book.cancel(order.id, inventory)
    assert order.status == "cancelled"
    assert inventory.get("LAMP").stock == 3


def test_cancel_restores_full_quantity(inventory):
    book = OrderBook()
    original = inventory.get("LAMP").stock
    order = book.checkout(_cart(inventory, LAMP=3), inventory)
    assert inventory.get("LAMP").stock == 0
    book.cancel(order.id, inventory)
    assert inventory.get("LAMP").stock == original


def test_cancel_restores_multi_line_quantities(inventory):
    book = OrderBook()
    lamp, tea = inventory.get("LAMP").stock, inventory.get("TEA").stock
    order = book.checkout(_cart(inventory, LAMP=2, TEA=3), inventory)
    book.cancel(order.id, inventory)
    assert inventory.get("LAMP").stock == lamp
    assert inventory.get("TEA").stock == tea


def test_shipped_order_cannot_be_cancelled(inventory):
    book = OrderBook()
    order = book.checkout(_cart(inventory, TEA=1), inventory)
    book.advance(order.id)
    book.advance(order.id)
    with pytest.raises(InvalidTransition):
        book.cancel(order.id, inventory)


def test_ids_increase(inventory):
    book = OrderBook()
    a = book.checkout(_cart(inventory, TEA=1), inventory)
    b = book.checkout(_cart(inventory, TEA=1), inventory)
    assert (a.id, b.id) == (1, 2)
