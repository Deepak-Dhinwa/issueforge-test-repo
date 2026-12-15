"""Domain objects shared across shopkit."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone

# Order lifecycle: pending -> paid -> shipped -> delivered.
# An order can be cancelled while it is pending or paid.
PENDING = "pending"
PAID = "paid"
SHIPPED = "shipped"
DELIVERED = "delivered"
CANCELLED = "cancelled"

NEXT_STATUS = {PENDING: PAID, PAID: SHIPPED, SHIPPED: DELIVERED}
CANCELLABLE = {PENDING, PAID}


@dataclass
class Product:
    sku: str
    name: str
    price: float
    stock: int = 0
    category: str = "general"

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Product":
        return cls(**d)


@dataclass
class OrderLine:
    sku: str
    name: str
    unit_price: float
    qty: int

    @property
    def line_total(self) -> float:
        return round(self.unit_price * self.qty, 2)


@dataclass
class Order:
    id: int
    lines: list[OrderLine]
    subtotal: float
    discount: float
    tax: float
    total: float
    coupon: str | None = None
    status: str = PENDING
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> dict:
        d = asdict(self)
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "Order":
        d = dict(d)
        d["lines"] = [OrderLine(**line) for line in d["lines"]]
        return cls(**d)
