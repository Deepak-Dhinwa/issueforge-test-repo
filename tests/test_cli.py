import csv
import io

from shopkit.cli import main


def run(tmp_path, *args):
    out = io.StringIO()
    code = main(["--file", str(tmp_path / "shop.json"), *args], out=out)
    return code, out.getvalue()


def test_full_flow(tmp_path):
    assert run(tmp_path, "init")[0] == 0
    code, text = run(tmp_path, "products")
    assert code == 0 and "BAG-JUTE" in text and "page 1 of" in text

    code, text = run(tmp_path, "order", "MUG-RED:2", "TEA-EARL", "--coupon", "SAVE10")
    assert code == 0 and "order #1" in text

    assert "pending" in run(tmp_path, "orders")[1]
    assert "now paid" in run(tmp_path, "advance", "1")[1]

    code, text = run(tmp_path, "report")
    assert "orders:  1" in text and "units sold: 3" in text


def test_errors_are_reported_not_raised(tmp_path):
    run(tmp_path, "init")
    code, text = run(tmp_path, "order", "NOPE")
    assert code == 1 and "error" in text
    code, text = run(tmp_path, "order", "BAG-TOTE:99")
    assert code == 1 and "error" in text


def test_requires_init(tmp_path):
    code, text = run(tmp_path, "orders")
    assert code == 1 and "init" in text


def test_init_does_not_overwrite(tmp_path):
    run(tmp_path, "init")
    assert run(tmp_path, "init")[0] == 1
    assert run(tmp_path, "init", "--force")[0] == 0


def test_export_orders_csv(tmp_path):
    run(tmp_path, "init")
    assert run(tmp_path, "order", "MUG-RED:2", "TEA-EARL")[0] == 0
    assert run(tmp_path, "order", "BAG-JUTE:3")[0] == 0

    out_path = tmp_path / "out.csv"
    code, text = run(tmp_path, "export", str(out_path))
    assert code == 0 and "3 rows" in text

    with open(out_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == [
            "order_id", "created_at", "status", "sku", "name", "qty", "unit_price", "line_total",
        ]
        rows = list(reader)

    assert len(rows) == 3
    assert [(r["order_id"], r["sku"], int(r["qty"])) for r in rows] == [
        ("1", "MUG-RED", 2),
        ("1", "TEA-EARL", 1),
        ("2", "BAG-JUTE", 3),
    ]
    for r in rows:
        assert r["created_at"] and r["status"] == "pending"
        assert abs(float(r["line_total"]) - int(r["qty"]) * float(r["unit_price"])) < 0.005


def test_export_with_no_orders_writes_only_header(tmp_path):
    run(tmp_path, "init")
    out_path = tmp_path / "empty.csv"
    code, text = run(tmp_path, "export", str(out_path))
    assert code == 0 and "0 rows" in text

    with open(out_path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert rows == [[
        "order_id", "created_at", "status", "sku", "name", "qty", "unit_price", "line_total",
    ]]
