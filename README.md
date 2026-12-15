# shopkit

A small shop you run from the command line: a product catalogue with stock
levels, a cart with coupons and sales tax, orders that move from pending to
delivered (or get cancelled), sales reports, and a JSON file that keeps it all
between runs.

This repository is a test target for [IssueForge](https://github.com/Deepak-Dhinwa/issueforge):
issues opened here are picked up by the agent, which answers with a pull request.

## Try it

```bash
python -m shopkit init                              # shop.json with 25 starter products
python -m shopkit products --search mug
python -m shopkit order MUG-RED:2 TEA-EARL --coupon SAVE10
python -m shopkit orders
python -m shopkit advance 1                         # pending -> paid -> shipped -> delivered
python -m shopkit cancel 1                          # only while pending or paid
python -m shopkit report
python -m shopkit low-stock --threshold 10
```

Coupons: `SAVE10` (10% off), `SAVE25` (25% off), `FLAT5` ($5 off). Tax is 8%.

## Layout

| Module | What it does |
|---|---|
| `shopkit/models.py` | `Product`, `Order`, `OrderLine` and the order statuses |
| `shopkit/inventory.py` | catalogue, search, stock reserve/release/restock |
| `shopkit/cart.py` | cart, coupons, tax |
| `shopkit/orders.py` | checkout (all-or-nothing stock reservation), order lifecycle |
| `shopkit/reports.py` | sales summary, top products, revenue by status |
| `shopkit/storage.py` | save/load the shop as JSON |
| `shopkit/cli.py` | the command-line interface |
| `shopkit/text.py`, `shopkit/pagination.py` | text and paging helpers |

## Run the tests

```bash
pip install pytest
python -m pytest -q
```

Standard library only; Python 3.10+.
