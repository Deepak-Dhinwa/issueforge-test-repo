import pytest

from shopkit.inventory import Inventory
from shopkit.models import Product


@pytest.fixture
def inventory():
    return Inventory([
        Product("MUG", "Red mug", 10.00, 20, "kitchen"),
        Product("TEA", "Earl Grey tea", 5.00, 50, "tea"),
        Product("LAMP", "Desk lamp", 40.00, 3, "home"),
    ])
