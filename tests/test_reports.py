from shopkit.cart import Cart
from shopkit.models import CANCELLED
from shopkit.orders import OrderBook
from shopkit.reports import revenue_by_status, sales_summary, top_products


def _book(inventory):
    book = OrderBook()
    for items in ({"MUG": 2}, {"TEA": 3, "MUG": 1}, {"LAMP": 1}):
        cart = Cart()
        for sku, qty in items.items():
            cart.add_product(inventory.get(sku), qty)
        book.checkout(cart, inventory)
    return book


def test_summary(inventory):
    s = sales_summary(_book(inventory).all())
    assert s.order_count == 3
    assert s.units_sold == 7
    assert s.revenue == round(21.60 + 27.00 + 43.20, 2)
    assert s.average_order_value == round(s.revenue / 3, 2)


def test_summary_of_nothing():
    s = sales_summary([])
    assert (s.order_count, s.revenue, s.average_order_value) == (0, 0.0, 0.0)


def test_top_products(inventory):
    assert top_products(_book(inventory).all(), 2) == [("Red mug", 3), ("Earl Grey tea", 3)]


def test_revenue_by_status(inventory):
    book = _book(inventory)
    book.advance(1)
    by = revenue_by_status(book.all())
    assert by == {"paid": 21.60, "pending": round(27.00 + 43.20, 2)}


def test_summary_excludes_cancelled(inventory):
    book = _book(inventory)
    book.cancel(1, inventory)
    s = sales_summary(book.all())
    assert s.order_count == 2
    assert s.revenue == round(27.00 + 43.20, 2)
    assert s.units_sold == 5
    assert s.average_order_value == round((27.00 + 43.20) / 2, 2)


def test_summary_of_only_cancelled_orders(inventory):
    book = OrderBook()
    cart = Cart()
    cart.add_product(inventory.get("MUG"), 2)
    book.checkout(cart, inventory)
    book.cancel(1, inventory)
    s = sales_summary(book.all())
    assert (s.order_count, s.revenue, s.average_order_value, s.units_sold) == (0, 0.0, 0.0, 0)


def test_top_products_excludes_cancelled(inventory):
    book = _book(inventory)
    book.cancel(1, inventory)
    assert top_products(book.all(), 2) == [("Earl Grey tea", 3), ("Red mug", 1)]


def test_revenue_by_status_still_lists_cancelled(inventory):
    book = _book(inventory)
    book.cancel(1, inventory)
    by = revenue_by_status(book.all())
    assert by[CANCELLED] == 21.60
    assert by["pending"] == round(27.00 + 43.20, 2)
