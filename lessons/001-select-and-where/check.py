"""Check for lesson 001. Run it with: python go.py check"""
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

def test_step_1_all_customers(run):
    con, ans = run
    f = kit.answer(ans, 1)
    kit.columns(f, 1, ["CustomerID", "Country", "SignupDate"])
    kit.rows(f, 1, 2000, "one row for each customer")


def test_step_2_three_columns(run):
    con, ans = run
    f = kit.answer(ans, 2)
    kit.columns(f, 2, ["OrderID", "CustomerID", "Amount"])
    kit.rows(f, 2, 100000, "every order")


def test_step_3_returned_orders(run):
    con, ans = run
    f = kit.answer(ans, 3)
    kit.columns(f, 3, ["OrderID", "Status", "Amount"])
    orders = kit.table(con, "Orders")
    kit.rows(f, 3, int((orders["status"] == "returned").sum()), "only the returned orders")
    assert set(f["status"]) == {"returned"}, "Step 3: every row must have the Status returned."


def test_step_4_brackets(run):
    con, ans = run
    f = kit.answer(ans, 4)
    kit.columns(f, 4, ["OrderID", "Status", "Amount"])
    o = kit.table(con, "Orders")
    want = o[o["status"].isin(["returned", "cancelled"]) & (o["amount"] > 400)]
    kit.rows(f, 4, len(want), "returned or cancelled, with Amount over 400. Did you use brackets?")
    assert sorted(f["orderid"]) == sorted(want["orderid"]), "Step 4: the OrderID values are not the right ones."


def test_step_5_between(run):
    con, ans = run
    f = kit.answer(ans, 5)
    kit.columns(f, 5, ["OrderID", "Status", "Amount"])
    o = kit.table(con, "Orders")
    want = o[(o["amount"] >= 400) & (o["amount"] <= 450)]
    kit.rows(f, 5, len(want), "Amount from 400 to 450. BETWEEN includes both ends")
    assert sorted(f["orderid"]) == sorted(want["orderid"]), "Step 5: the OrderID values are not the right ones."


def test_step_6_in_list(run):
    con, ans = run
    f = kit.answer(ans, 6)
    kit.columns(f, 6, ["OrderID", "Status", "Amount"])
    o = kit.table(con, "Orders")
    want = o[o["status"].isin(["returned", "cancelled"]) & (o["amount"] >= 400) & (o["amount"] <= 450)]
    kit.rows(f, 6, len(want), "returned or cancelled, with Amount from 400 to 450")
    assert sorted(f["orderid"]) == sorted(want["orderid"]), "Step 6: the OrderID values are not the right ones."


def test_step_7_calculated_column(run):
    con, ans = run
    f = kit.answer(ans, 7)
    kit.columns(f, 7, ["OrderID", "Amount", "AmountWithTax"])
    kit.rows(f, 7, 50, "the orders of customer 1")
    row = f[f["orderid"] == 2000]
    assert len(row) == 1 and abs(float(row["amountwithtax"].iloc[0]) - 294.0) < 0.001, "Step 7: OrderID 2000 must have AmountWithTax 294."


def test_the_script_can_run_twice():
    con, _ = kit.run_steps(WORK)
    kit.run_steps(WORK, con)


def test_explain_it_back():
    words = tsql_run.explain_words(WORK)
    assert words >= 25, f"Write at least 25 words after -- EXPLAIN: in work.sql. You wrote {words}."


# ---- Step 8: the student's own problem, and the 4-line card
def test_step_8_my_problem():
    con = _my_con()

    def t(name):
        return tsql_run.table(con, name)

    try:
        got = t("Answer")
    except Exception:
        raise AssertionError("Step 8: save your result in a table named #Answer (SELECT ... INTO #Answer).")
    want = _expected(t)
    names = ['orderid', 'orderdate', 'amount']
    assert list(got.columns) == names, f"Step 8: #Answer must have the columns OrderID, OrderDate, Amount. You have {', '.join(got.columns)}."
    assert len(got) == len(want), f"Step 8: #Answer must have {len(want)} rows. You have {len(got)}. Check your filters and your joins."
    assert _tidy(got, names) == _tidy(want, names), f"Step 8: the row count is right, but some values are not. Read the request again."


def test_step_8_card():
    text = WORK.read_text(encoding="utf-8")
    for line in ("understand", "plan", "carry out", "look back"):
        found = re.findall(rf"^--[ \t]*CARD[ \t]+{line}:(.*)$", text, re.MULTILINE | re.IGNORECASE)
        assert found and len(found[-1].split()) >= 3, f"Step 8: write at least 3 words after '-- CARD {line}:' in work.sql."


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
    return o[(o["status"] == "cancelled") & (o["amount"].astype(float) > 450)][["orderid", "orderdate", "amount"]]


def _my_con():
    return kit.run_steps(WORK)[0]
