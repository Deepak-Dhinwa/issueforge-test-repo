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
