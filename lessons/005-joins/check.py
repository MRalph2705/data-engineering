"""Check for lesson 005. Run it with: python go.py check"""
import re
import pandas as pd
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import sqlbasics_kit as kit  # noqa: E402
import tsql_run  # noqa: E402

WORK = Path(__file__).parent / "work.sql"


@pytest.fixture(scope="module")
def run():
    return kit.run_steps(WORK)

def test_step_1_inner_join(run):
    con, ans = run
    f = kit.answer(ans, 1)
    kit.columns(f, 1, ["OrderID", "Country", "Amount"])
    kit.rows(f, 1, 100000, "each order matches exactly one customer")


def test_step_2_orders_with_parcel(run):
    con, ans = run
    f = kit.answer(ans, 2)
    kit.columns(f, 2, ["OrdersWithParcel"])
    kit.value(f, 2, "orderswithparcel", kit.table(con, "Shipments")["orderid"].nunique())


def test_step_3_left_join_missing(run):
    con, ans = run
    f = kit.answer(ans, 3)
    kit.columns(f, 3, ["Status", "Orders"])
    kit.rows(f, 3, 2, "only cancelled and returned orders have no shipment")
    assert set(f["status"]) == {"cancelled", "returned"} and (f["orders"] == 10000).all(), "Step 3: each Status must have 10000 orders."


def test_step_4_rows_multiply(run):
    con, ans = run
    f = kit.answer(ans, 4)
    kit.columns(f, 4, ["JoinedRows", "DistinctOrders"])
    s = kit.table(con, "Shipments")
    kit.value(f, 4, "joinedrows", 100000 - s["orderid"].nunique() + len(s))
    kit.value(f, 4, "distinctorders", 100000)


def test_step_5_one_row_per_order(run):
    con, ans = run
    f = kit.answer(ans, 5)
    kit.columns(f, 5, ["OrderID", "Parcels"])
    kit.rows(f, 5, 100000, "one row for each order")
    assert int(f["parcels"].sum()) == len(kit.table(con, "Shipments")), "Step 5: the sum of Parcels must be 85000. Use COUNT(s.ShipmentID), not COUNT(*)."


def test_the_script_can_run_twice():
    con, _ = kit.run_steps(WORK)
    kit.run_steps(WORK, con)


def test_explain_it_back():
    words = tsql_run.explain_words(WORK)
    assert words >= 25, f"Write at least 25 words after -- EXPLAIN: in work.sql. You wrote {words}."


# ---- Step 6: the student's own problem, and the 4-line card
def test_step_6_my_problem():
    con = _my_con()

    def t(name):
        return tsql_run.table(con, name)

    try:
        got = t("Answer")
    except Exception:
        raise AssertionError("Step 6: save your result in a table named #Answer (SELECT ... INTO #Answer).")
    want = _expected(t)
    names = ['country', 'orders', 'totalamount']
    assert list(got.columns) == names, f"Step 6: #Answer must have the columns Country, Orders, TotalAmount. You have {', '.join(got.columns)}."
    assert len(got) == len(want), f"Step 6: #Answer must have {len(want)} rows. You have {len(got)}. Check your filters and your joins."
    assert _tidy(got, names) == _tidy(want, names), f"Step 6: the row count is right, but some values are not. Read the request again."


def test_step_6_card():
    text = WORK.read_text(encoding="utf-8")
    for line in ("understand", "plan", "carry out", "look back"):
        found = re.findall(rf"^--[ \t]*CARD[ \t]+{line}:(.*)$", text, re.MULTILINE | re.IGNORECASE)
        assert found and len(found[-1].split()) >= 3, f"Step 6: write at least 3 words after '-- CARD {line}:' in work.sql."


def _tidy(frame, names):
    out = frame[names].copy()
    for name in names:
        column = out[name]
        if "date" in name or "monthstart" in name:
            out[name] = pd.to_datetime(column).dt.strftime("%Y-%m-%d")
        elif name in ("status", "country", "carriername"):
            out[name] = column.astype(str)
        else:
            out[name] = pd.to_numeric(column).astype(float).round(2).fillna(-1)
    return sorted(out.itertuples(index=False, name=None))


def _expected(t):
    o, c, s = t("Orders").astype({"amount": float}), t("Customers"), t("Shipments")
    o = o[~o["orderid"].isin(s["orderid"])].merge(c[["customerid", "country"]], on="customerid")
    return o.groupby("country", as_index=False).agg(orders=("orderid", "count"), totalamount=("amount", "sum"))


def _my_con():
    return kit.run_steps(WORK)[0]
