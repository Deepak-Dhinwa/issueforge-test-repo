"""Saving and loading the shop's state as JSON."""

from __future__ import annotations

import json
from pathlib import Path

from .inventory import Inventory
from .models import Order, Product
from .orders import OrderBook


def save(path: str | Path, inventory: Inventory, orders: OrderBook) -> None:
    data = {
        "products": [p.to_dict() for p in inventory.all()],
        "orders": [o.to_dict() for o in orders.all()],
    }
    tmp = Path(path).with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    tmp.replace(path)


def load(path: str | Path) -> tuple[Inventory, OrderBook]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    inventory = Inventory([Product.from_dict(p) for p in data.get("products", [])])
    orders = OrderBook([Order.from_dict(o) for o in data.get("orders", [])])
    return inventory, orders
