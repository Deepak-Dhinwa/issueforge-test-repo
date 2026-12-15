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


@dataclass
class Cart:
    items: list[Item] = field(default_factory=list)
    coupon: str | None = None

    def add(self, name: str, price: float, qty: int = 1) -> None:
        if price < 0:
            raise ValueError("price cannot be negative")
        if qty < 1:
            raise ValueError("qty must be at least 1")
        for item in self.items:
            if item.name == name:
                item.qty += qty
                return
        self.items.append(Item(name, price, qty))

    def remove(self, name: str) -> None:
        self.items = [i for i in self.items if i.name != name]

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
        return amount

    def total(self) -> float:
        taxed = (self.subtotal() - self.discount()) * (1 + TAX_RATE)
        return round(taxed, 2)
