"""Product catalogue and stock levels."""

from __future__ import annotations

from .errors import OutOfStock, UnknownProduct
from .models import Product


class Inventory:
    def __init__(self, products: list[Product] | None = None) -> None:
        self._products: dict[str, Product] = {}
        for p in products or []:
            self.add_product(p)

    def add_product(self, product: Product) -> None:
        if product.sku in self._products:
            raise ValueError(f"duplicate sku {product.sku!r}")
        if product.price < 0 or product.stock < 0:
            raise ValueError("price and stock cannot be negative")
        self._products[product.sku] = product

    def get(self, sku: str) -> Product:
        try:
            return self._products[sku]
        except KeyError:
            raise UnknownProduct(sku) from None

    def all(self) -> list[Product]:
        return sorted(self._products.values(), key=lambda p: p.sku)

    def search(self, query: str) -> list[Product]:
        q = query.strip().lower()
        return [p for p in self.all() if q in p.name.lower() or q in p.category.lower()]

    def restock(self, sku: str, qty: int) -> int:
        if qty < 1:
            raise ValueError("qty must be at least 1")
        product = self.get(sku)
        product.stock += qty
        return product.stock

    def reserve(self, sku: str, qty: int) -> None:
        """Take `qty` units out of stock for an order."""
        product = self.get(sku)
        if product.stock < qty:
            raise OutOfStock(f"{sku}: wanted {qty}, have {product.stock}")
        product.stock -= qty

    def release(self, sku: str, qty: int) -> None:
        """Put `qty` units back, e.g. when an order is cancelled."""
        self.get(sku).stock += qty

    def low_stock(self, threshold: int = 5) -> list[Product]:
        return [p for p in self.all() if p.stock <= threshold]

    def stock_value(self) -> float:
        return round(sum(p.price * p.stock for p in self.all()), 2)
