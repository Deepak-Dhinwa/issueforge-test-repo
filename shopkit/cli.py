"""Command-line interface for running the shop.

    python -m shopkit init                       # create shop.json with the starter catalogue
    python -m shopkit products [--search Q] [--page N]
    python -m shopkit restock SKU QTY
    python -m shopkit order SKU:QTY [SKU:QTY ...] [--coupon CODE]
    python -m shopkit orders
    python -m shopkit advance ORDER_ID
    python -m shopkit cancel ORDER_ID
    python -m shopkit report
    python -m shopkit export FILE.csv
    python -m shopkit low-stock [--threshold N]

The shop file defaults to ./shop.json; set SHOPKIT_FILE or pass --file to change it.
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
from pathlib import Path

from . import storage
from .cart import Cart
from .catalog import STARTER_PRODUCTS
from .errors import ShopError
from .inventory import Inventory
from .orders import OrderBook
from .pagination import page_count, paginate
from .reports import revenue_by_status, sales_summary, top_products
from .text import truncate

PER_PAGE = 10


def _money(x: float) -> str:
    return f"${x:,.2f}"


def _parse_line(spec: str) -> tuple[str, int]:
    sku, _, qty = spec.partition(":")
    if not sku:
        raise argparse.ArgumentTypeError(f"bad item {spec!r}, expected SKU or SKU:QTY")
    try:
        n = int(qty) if qty else 1
    except ValueError:
        raise argparse.ArgumentTypeError(f"bad quantity in {spec!r}") from None
    return sku, n


def cmd_init(path: Path, args, out) -> int:
    if path.exists() and not args.force:
        print(f"{path} already exists (use --force to overwrite)", file=out)
        return 1
    inv = Inventory([type(p)(**p.to_dict()) for p in STARTER_PRODUCTS])
    storage.save(path, inv, OrderBook())
    print(f"created {path} with {len(inv.all())} products", file=out)
    return 0


def cmd_products(inv: Inventory, args, out) -> int:
    items = inv.search(args.search) if args.search else inv.all()
    if not items:
        print("no products found", file=out)
        return 0
    page = paginate(items, args.page, PER_PAGE)
    for p in page:
        print(f"{p.sku:<10} {truncate(p.name, 24):<24} {_money(p.price):>9}  stock {p.stock}", file=out)
    print(f"page {args.page} of {page_count(len(items), PER_PAGE)}", file=out)
    return 0


def cmd_order(inv: Inventory, book: OrderBook, args, out) -> int:
    cart = Cart()
    for sku, qty in args.items:
        cart.add_product(inv.get(sku), qty)
    if args.coupon:
        cart.apply_coupon(args.coupon)
    order = book.checkout(cart, inv)
    print(f"order #{order.id}: {len(order.lines)} line(s), total {_money(order.total)}", file=out)
    return 0


def cmd_orders(book: OrderBook, out) -> int:
    for o in book.all():
        print(f"#{o.id:<4} {o.status:<10} {_money(o.total):>10}  {o.created_at[:10]}", file=out)
    return 0


def cmd_report(book: OrderBook, out) -> int:
    orders = book.all()
    s = sales_summary(orders)
    print(f"orders:  {s.order_count}", file=out)
    print(f"revenue: {_money(s.revenue)}", file=out)
    print(f"average order: {_money(s.average_order_value)}", file=out)
    print(f"units sold: {s.units_sold}", file=out)
    print("top products:", file=out)
    for name, units in top_products(orders):
        print(f"  {name}: {units}", file=out)
    print("revenue by status:", file=out)
    for status, amount in revenue_by_status(orders).items():
        print(f"  {status}: {_money(amount)}", file=out)
    return 0


EXPORT_COLUMNS = ["order_id", "created_at", "status", "sku", "name", "qty", "unit_price", "line_total"]


def cmd_export(book: OrderBook, path: Path, out) -> int:
    rows = 0
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(EXPORT_COLUMNS)
        for o in book.all():
            for line in o.lines:
                writer.writerow([
                    o.id, o.created_at, o.status, line.sku, line.name,
                    line.qty, line.unit_price, line.line_total,
                ])
                rows += 1
    print(f"wrote {rows} rows to {path}", file=out)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="shopkit", description="Run a small shop from the command line.")
    p.add_argument("--file", default=os.environ.get("SHOPKIT_FILE", "shop.json"))
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("init")
    s.add_argument("--force", action="store_true")

    s = sub.add_parser("products")
    s.add_argument("--search")
    s.add_argument("--page", type=int, default=1)

    s = sub.add_parser("restock")
    s.add_argument("sku")
    s.add_argument("qty", type=int)

    s = sub.add_parser("order")
    s.add_argument("items", nargs="+", type=_parse_line, metavar="SKU[:QTY]")
    s.add_argument("--coupon")

    sub.add_parser("orders")

    s = sub.add_parser("advance")
    s.add_argument("order_id", type=int)

    s = sub.add_parser("cancel")
    s.add_argument("order_id", type=int)

    sub.add_parser("report")

    s = sub.add_parser("export")
    s.add_argument("path")

    s = sub.add_parser("low-stock")
    s.add_argument("--threshold", type=int, default=5)
    return p


def main(argv: list[str] | None = None, out=None) -> int:
    out = out or sys.stdout
    args = build_parser().parse_args(argv)
    path = Path(args.file)
    if args.command == "init":
        return cmd_init(path, args, out)
    if not path.exists():
        print(f"{path} not found; run 'shopkit init' first", file=out)
        return 1
    inv, book = storage.load(path)
    try:
        if args.command == "products":
            return cmd_products(inv, args, out)
        if args.command == "orders":
            return cmd_orders(book, out)
        if args.command == "report":
            return cmd_report(book, out)
        if args.command == "export":
            return cmd_export(book, Path(args.path), out)
        if args.command == "low-stock":
            for prod in inv.low_stock(args.threshold):
                print(f"{prod.sku:<10} {prod.name:<28} stock {prod.stock}", file=out)
            return 0
        if args.command == "restock":
            left = inv.restock(args.sku, args.qty)
            print(f"{args.sku}: stock now {left}", file=out)
        elif args.command == "order":
            cmd_order(inv, book, args, out)
        elif args.command == "advance":
            o = book.advance(args.order_id)
            print(f"order #{o.id} is now {o.status}", file=out)
        elif args.command == "cancel":
            o = book.cancel(args.order_id, inv)
            print(f"order #{o.id} cancelled", file=out)
        storage.save(path, inv, book)
        return 0
    except (ShopError, KeyError, ValueError) as e:
        print(f"error: {e}", file=out)
        return 1
