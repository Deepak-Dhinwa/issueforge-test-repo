"""Turning carts into orders, and moving orders through their lifecycle."""

from __future__ import annotations

from .cart import Cart
from .errors import EmptyCart, InvalidTransition
from .inventory import Inventory
from .models import CANCELLABLE, CANCELLED, NEXT_STATUS, Order, OrderLine


class OrderBook:
    def __init__(self, orders: list[Order] | None = None) -> None:
        self._orders: dict[int, Order] = {o.id: o for o in orders or []}

    def _next_id(self) -> int:
        return max(self._orders, default=0) + 1

    def get(self, order_id: int) -> Order:
        try:
            return self._orders[order_id]
        except KeyError:
            raise KeyError(f"no order {order_id}") from None

    def all(self) -> list[Order]:
        return [self._orders[k] for k in sorted(self._orders)]

    def checkout(self, cart: Cart, inventory: Inventory) -> Order:
        """Reserve stock for every item and record the order.

        Either every item is reserved or none is: if one item is out of stock,
        the ones already reserved are put back before the error is raised.
        """
        if not cart.items:
            raise EmptyCart("cannot check out an empty cart")
        reserved: list[tuple[str, int]] = []
        try:
            for item in cart.items:
                inventory.reserve(item.sku, item.qty)
                reserved.append((item.sku, item.qty))
        except Exception:
            for sku, qty in reserved:
                inventory.release(sku, qty)
            raise
        order = Order(
            id=self._next_id(),
            lines=[OrderLine(i.sku, i.name, i.price, i.qty) for i in cart.items],
            subtotal=cart.subtotal(),
            discount=cart.discount(),
            tax=cart.tax(),
            total=cart.total(),
            coupon=cart.coupon,
        )
        self._orders[order.id] = order
        return order

    def advance(self, order_id: int) -> Order:
        """Move an order to its next status (pending -> paid -> shipped -> delivered)."""
        order = self.get(order_id)
        if order.status not in NEXT_STATUS:
            raise InvalidTransition(f"order {order_id} is {order.status}")
        order.status = NEXT_STATUS[order.status]
        return order

    def cancel(self, order_id: int, inventory: Inventory) -> Order:
        """Cancel an order and put its items back in stock."""
        order = self.get(order_id)
        if order.status not in CANCELLABLE:
            raise InvalidTransition(f"order {order_id} is {order.status} and cannot be cancelled")
        for line in order.lines:
            inventory.release(line.sku, line.qty)
        order.status = CANCELLED
        return order
