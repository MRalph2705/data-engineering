"""Check for lesson 017. Run it with: python go.py check"""
import csv
import io
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import pybasics_kit as kit  # noqa: E402

try:
    import pandas as pd
except ImportError:  # a plain message for a beginner
    pd = None

WORK = Path(__file__).parent / "work.py"

ORDERS = ("order_id,customer,region,quantity,price\n1,ann,north,2,3.50\n2,raj,south,1,10.00\n3,ann,north,5,1.20\n"
          "4,eve,east,3,2.00\n5,raj,south,2,0.99\n6,bo,north,4,2.50\n7,eve,east,1,10.00\n8,cy,west,6,0.50\n")
CUSTOMERS = "customer,tier\nann,gold\nraj,silver\neve,gold\nbo,bronze\n"


def plain_rows(text):
    """The expected rows, read with the csv module (not pandas)."""
    rows = list(csv.DictReader(io.StringIO(text)))
    for row in rows:
        for key in ("order_id", "quantity"):
            if key in row:
                row[key] = int(row[key])
        if "price" in row:
            row["price"] = float(row["price"])
        if "quantity" in row:
            row["total"] = row["quantity"] * row["price"]
    return rows


@pytest.fixture(scope="module")
def w():
    if pd is None:
        raise AssertionError("pandas is not installed. Type this in the black window: pip install pandas")
    return kit.load_work(WORK)


@pytest.fixture()
def orders(w):
    return kit.call(w.load_table, ORDERS)


def records(df):
    return df.to_dict("records")


def test_load_table(w):
    df = kit.call(w.load_table, ORDERS)
    assert isinstance(df, pd.DataFrame), f"load_table must return a DataFrame. You return {type(df).__name__}."
    assert df.shape == (8, 5), f"The table must have 8 rows and 5 columns. You have shape {df.shape}."
    assert list(df.columns) == ["order_id", "customer", "region", "quantity", "price"], f"The columns are wrong: {list(df.columns)}."
    assert pd.api.types.is_integer_dtype(df["quantity"]), "quantity must be a whole-number column. pandas reads it that way from the text."
    assert df["price"].sum() == pytest.approx(30.69), "The prices are wrong. Read the text with pd.read_csv(io.StringIO(text))."


def test_select_and_filter(w, orders):
    got = kit.call(w.names_and_quantity, orders)
    assert list(got.columns) == ["customer", "quantity"], f"names_and_quantity must give the columns customer and quantity. You have {list(got.columns)}."
    assert len(got) == 8
    before = orders.copy()
    t = kit.call(w.with_total, orders)
    assert "total" not in orders.columns, "with_total changed the table that it received. Use .copy() first."
    assert orders.equals(before)
    want = [r["total"] for r in plain_rows(ORDERS)]
    assert list(t["total"]) == pytest.approx(want), f"The total column must be quantity * price: {want}. You have {list(t['total'])}."
    big = kit.call(w.big_in_region, t, "north", 6)
    assert list(big["order_id"]) == [1, 3, 6], f"big_in_region(t, 'north', 6) must keep the order ids [1, 3, 6]. You have {list(big['order_id'])}."
    assert list(w.big_in_region(t, "east", 100)["order_id"]) == [], "No east order has a total of 100. The result must have no rows."
    assert list(w.big_in_region(t, "south", 10)["order_id"]) == [2], "Only order 2 is a south order with a total of at least 10."


def test_group_by(w, orders):
    t = orders.assign(total=orders["quantity"] * orders["price"])
    got = kit.call(w.total_by_region, t)
    assert list(got.columns) == ["region", "total"], f"total_by_region must give the columns region and total. You have {list(got.columns)}. Use as_index=False."
    want = {}
    for row in plain_rows(ORDERS):
        want[row["region"]] = want.get(row["region"], 0) + row["total"]
    assert [r["region"] for r in records(got)] == sorted(want), f"The regions must be {sorted(want)}. You have {[r['region'] for r in records(got)]}."
    assert [r["total"] for r in records(got)] == pytest.approx([want[k] for k in sorted(want)])
    counts = kit.call(w.count_by_customer, orders)
    assert list(counts.columns) == ["customer", "orders"], f"count_by_customer must give the columns customer and orders. You have {list(counts.columns)}."
    want_counts = {}
    for row in plain_rows(ORDERS):
        want_counts[row["customer"]] = want_counts.get(row["customer"], 0) + 1
    assert {r["customer"]: r["orders"] for r in records(counts)} == want_counts


def test_merge(w, orders):
    customers = pd.read_csv(io.StringIO(CUSTOMERS))
    got = kit.call(w.add_tier, orders, customers)
    assert len(got) == 8, f"add_tier must keep all 8 orders. You have {len(got)} rows. Use how='left'."
    assert "tier" in got.columns, "The result needs a tier column."
    tiers = {r["customer"]: r["tier"] for r in plain_rows(CUSTOMERS)}
    for row in records(got):
        if row["customer"] in tiers:
            assert row["tier"] == tiers[row["customer"]], f"The tier of {row['customer']} must be {tiers[row['customer']]}. You have {row['tier']}."
        else:
            assert pd.isna(row["tier"]), f"{row['customer']} is not in the customers table. The tier must be empty (NaN)."
    assert list(got["order_id"]) == list(range(1, 9)), "The order of the rows must stay the same."


def test_memory(w):
    n = kit.call(w.make_numbers, 1000)
    assert n.shape == (1000, 3), f"make_numbers(1000) must have shape (1000, 3). You have {n.shape}."
    assert list(n.columns) == ["a", "b", "c"]
    assert list(n["a"][:3]) == [0, 1, 2] and n["a"].iloc[-1] == 999, "Each column must hold 0 up to n-1."
    assert str(n["a"].dtype) == "int64", f"The columns must be int64. You have {n['a'].dtype}."
    kit.same(w.bytes_per_row, (n,), 24.0, hint="3 columns of 8 bytes each.")
    assert w.bytes_per_row(w.make_numbers(10)) == 24.0
    kit.same(w.gigabytes_for, (1_000_000_000, 24), 24.0)
    kit.same(w.gigabytes_for, (1_000_000, 24), 0.024)
    kit.same(w.gigabytes_for, (0, 24), 0.0)


def test_real_problem(w):
    if not hasattr(w, "monthly_performance"):
        raise kit.NotWritten("NOT WRITTEN YET: write the function monthly_performance yourself, with its def line (Step 6).")
    rows = [("B", "2025-02-01", 300), ("A", "2025-01-05", 100), ("A", "2025-01-31", 260), ("A", "2025-02-01", 240),
            ("B", "2024-12-31", 10), ("B", "2025-02-28", 241), ("B", "2025-02-02", 0)]
    df = pd.DataFrame(rows, columns=["site", "arrived", "minutes"])
    before = df.copy()
    got = kit.call(w.monthly_performance, df)
    assert df.equals(before), "monthly_performance must not change df."
    assert list(got.columns) == ["site", "month", "attendances", "within", "percent"], f"The columns are wrong: {list(got.columns)}"
    keys = sorted({(s, d[:7]) for s, d, _ in rows})
    want = []
    for s, m in keys:
        values = [v for s2, d, v in rows if s2 == s and d[:7] == m]
        k = len([v for v in values if v <= 240])
        want.append([s, m, len(values), k, round(k / len(values) * 100, 1)])
    assert got.values.tolist() == want, f"The rows must be {want}. You have {got.values.tolist()}."


def test_card():
    """The four card lines must not be empty. A person judges what they say."""
    text = WORK.read_text(encoding="utf-8")
    block = text.split("# CARD", 1)[1].split("# EXPLAIN", 1)[0] if "# CARD" in text else ""
    for label in ("Understand", "Plan", "Carry out", "Look back"):
        found = re.search(rf"^# {label}:[ \t]*(.*)$", block, re.MULTILINE)
        words = re.findall(r"[A-Za-z0-9']+", found.group(1)) if found else []
        assert len(words) >= 3, f"NOT WRITTEN YET: write the card line '# {label}:' in work.py (3 words or more, on that line)."


def test_explain_it_back():
    words = kit.explain_words(WORK)
    assert words >= 40, f"Write at least 40 words after # EXPLAIN: in work.py. You wrote {words}."
