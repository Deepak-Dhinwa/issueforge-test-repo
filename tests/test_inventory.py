import pytest

from shopkit.errors import OutOfStock, UnknownProduct
from shopkit.models import Product


def test_get_and_unknown(inventory):
    assert inventory.get("MUG").name == "Red mug"
    with pytest.raises(UnknownProduct):
        inventory.get("NOPE")


def test_duplicate_sku_rejected(inventory):
    with pytest.raises(ValueError):
        inventory.add_product(Product("MUG", "Another mug", 1.0))


def test_search_by_name_and_category(inventory):
    assert [p.sku for p in inventory.search("mug")] == ["MUG"]
    assert [p.sku for p in inventory.search("TEA")] == ["TEA"]


def test_reserve_and_release(inventory):
    inventory.reserve("LAMP", 2)
    assert inventory.get("LAMP").stock == 1
    with pytest.raises(OutOfStock):
        inventory.reserve("LAMP", 2)
    inventory.release("LAMP", 2)
    assert inventory.get("LAMP").stock == 3


def test_restock(inventory):
    assert inventory.restock("LAMP", 7) == 10


def test_low_stock_and_value(inventory):
    assert [p.sku for p in inventory.low_stock()] == ["LAMP"]
    assert inventory.stock_value() == 20 * 10 + 50 * 5 + 3 * 40
