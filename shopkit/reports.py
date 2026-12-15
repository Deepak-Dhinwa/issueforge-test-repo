"""Sales reports."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from .models import CANCELLED, Order


@dataclass
class SalesSummary:
    order_count: int
    revenue: float
    average_order_value: float
    units_sold: int


def sales_summary(orders: list[Order]) -> SalesSummary:
    active = [o for o in orders if o.status != CANCELLED]
    revenue = round(sum(o.total for o in active), 2)
    count = len(active)
    units = sum(line.qty for o in active for line in o.lines)
    aov = round(revenue / count, 2) if count else 0.0
    return SalesSummary(order_count=count, revenue=revenue,
                        average_order_value=aov, units_sold=units)


def top_products(orders: list[Order], n: int = 3) -> list[tuple[str, int]]:
    """The `n` best-selling products by units, as (name, units)."""
    units: Counter[str] = Counter()
    for o in orders:
        if o.status == CANCELLED:
            continue
        for line in o.lines:
            units[line.name] += line.qty
    return units.most_common(n)


def revenue_by_status(orders: list[Order]) -> dict[str, float]:
    out: dict[str, float] = {}
    for o in orders:
        out[o.status] = round(out.get(o.status, 0.0) + o.total, 2)
    return out
