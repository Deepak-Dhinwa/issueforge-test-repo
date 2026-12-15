"""A shopping cart with coupons and sales tax."""

from __future__ import annotations

from dataclasses import dataclass, field

TAX_RATE = 0.08  # 8% sales tax

# code -> (kind, amount): "percent" takes amount% off, "flat" takes amount off.
COUPONS: dict[str, tuple[str, float]] = {
    "SAVE10": ("percent", 10),
    "SAVE25": ("percent", 25),
    "FLAT5": ("flat", 5),
}


@dataclass
class Item:
    name: str
    price: float
    qty: int = 1
    sku: str = ""

    def __post_init__(self) -> None:
        if not self.sku:
            self.sku = self.name


@dataclass
class Cart:
    items: list[Item] = field(default_factory=list)
    coupon: str | None = None

    def add(self, name: str, price: float, qty: int = 1, sku: str = "") -> None:
        if price < 0:
            raise ValueError("price cannot be negative")
        if qty < 1:
            raise ValueError("qty must be at least 1")
        key = sku or name
        for item in self.items:
            if item.sku == key:
                item.qty += qty
                return
        self.items.append(Item(name, price, qty, key))

    def add_product(self, product, qty: int = 1) -> None:
        self.add(product.name, product.price, qty, sku=product.sku)

    def remove(self, sku_or_name: str) -> None:
        self.items = [i for i in self.items if sku_or_name not in (i.sku, i.name)]

    def apply_coupon(self, code: str) -> None:
        if code not in COUPONS:
            raise KeyError(f"unknown coupon {code!r}")
        self.coupon = code

    def subtotal(self) -> float:
        return round(sum(i.price * i.qty for i in self.items), 2)

    def discount(self) -> float:
        if not self.coupon:
            return 0.0
        kind, amount = COUPONS[self.coupon]
        if kind == "percent":
            return round(self.subtotal() * amount / 100, 2)
        return round(min(amount, self.subtotal()), 2)

    def tax(self) -> float:
        return round((self.subtotal() - self.discount()) * TAX_RATE, 2)

    def total(self) -> float:
        taxed = (self.subtotal() - self.discount()) * (1 + TAX_RATE)
        return round(taxed, 2)
