"""Check for lesson 002. Run it with: python go.py check"""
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


def kit_orders(con, customer):
    return [r[0] for r in con.execute(f"SELECT OrderID FROM Orders WHERE CustomerID = {customer}").fetchall()]


@pytest.fixture(scope="module")
def run():
    return kit.run_steps(WORK)

def test_step_1_order_by(run):
    con, ans = run
    f = kit.answer(ans, 1)
    kit.columns(f, 1, ["OrderID", "Amount"])
    kit.rows(f, 1, 50, "the orders of customer 1")
    want = set(kit_orders(con, 1))
    assert set(f["orderid"].astype(int)) == want, "Step 1: show only the orders of CustomerID = 1. Add WHERE CustomerID = 1."
    assert f["amount"].is_monotonic_decreasing, "Step 1: the biggest Amount must come first. Use ORDER BY Amount DESC."


def test_step_2_three_sort_keys(run):
    con, ans = run
    f = kit.answer(ans, 2)
    kit.columns(f, 2, ["CustomerID", "Country", "SignupDate"])
    c = kit.table(con, "Customers")
    c["d"] = kit.day(c["signupdate"])
    c = c.sort_values(["country", "d", "customerid"], ascending=[True, False, True])
    kit.rows(f, 2, 2000, "every customer")
    assert f["customerid"].tolist() == c["customerid"].tolist(), "Step 2: the order is wrong. Sort by Country, then SignupDate DESC, then CustomerID."


def test_step_3_top(run):
    con, ans = run
    f = kit.answer(ans, 3)
    kit.columns(f, 3, ["OrderID", "Amount"])
    o = kit.table(con, "Orders").sort_values(["amount", "orderid"], ascending=[False, True]).head(5)
    kit.rows(f, 3, 5, "TOP 5")
    assert f["orderid"].tolist() == o["orderid"].tolist(), "Step 3: the 5 OrderID values are wrong. Sort by Amount DESC, then OrderID."


def test_step_4_distinct(run):
    con, ans = run
    f = kit.answer(ans, 4)
    kit.columns(f, 4, ["CustomerID"])
    o = kit.table(con, "Orders")
    want = sorted(o[o["amount"] > 500]["customerid"].unique())
    kit.rows(f, 4, len(want), "each customer once. Did you use DISTINCT?")
    assert f["customerid"].tolist() == want, "Step 4: sort the result by CustomerID."


def test_step_5_distinct_top(run):
    con, ans = run
    f = kit.answer(ans, 5)
    kit.columns(f, 5, ["Amount"])
    want = sorted(kit.table(con, "Orders")["amount"].unique(), reverse=True)[:5]
    kit.rows(f, 5, 5, "5 different amounts")
    assert [float(x) for x in f["amount"]] == [float(x) for x in want], "Step 5: the amounts must be 504.99, 504.98, 504.97, 504.96, 504.95."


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
    names = ['orderid', 'orderdate']
    assert list(got.columns) == names, f"Step 6: #Answer must have the columns OrderID, OrderDate. You have {', '.join(got.columns)}."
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
    o = t("Orders")
    o = o[o["status"] == "returned"]
    return o.sort_values(["orderdate", "orderid"], ascending=False).head(10)[["orderid", "orderdate"]]


def _my_con():
    return kit.run_steps(WORK)[0]
