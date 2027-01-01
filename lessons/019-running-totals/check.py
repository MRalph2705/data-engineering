"""Check for lesson 019. Run it with: python go.py check"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import tsql_run  # noqa: E402

WORK = Path(__file__).parent / "work.sql"


@pytest.fixture(scope="module")
def db():
    con, _ = tsql_run.run(WORK)
    return con


def money(frame, *columns):
    out = frame.copy()
    for c in columns:
        out[c] = out[c].astype(float)
    return out


def daily_expected(db):
    orders = money(tsql_run.table(db, "Orders"), "amount")
    daily = orders.groupby("orderdate", as_index=False).agg(orders=("orderid", "count"), sales=("amount", "sum"))
    return daily.sort_values("orderdate").reset_index(drop=True)


def test_daily_sales(db):
    got = money(tsql_run.table(db, "DailySales"), "sales").sort_values("orderdate").reset_index(drop=True)
    want = daily_expected(db)
    assert list(got.columns) == ["orderdate", "orders", "sales"], f"#DailySales must have the columns OrderDate, Orders, Sales. You have {list(got.columns)}."
    assert len(got) == 730, f"#DailySales must have 730 rows (one for each OrderDate). You have {len(got)}."
    assert got["orders"].tolist() == want["orders"].tolist(), "The Orders column (the count of orders for each day) is wrong."
    assert np.allclose(got["sales"], want["sales"]), "The Sales column (the sum of Amount for each day) is wrong."


def test_running_sales(db):
    got = money(tsql_run.table(db, "RunningSales"), "sales", "runningsales").sort_values("orderdate").reset_index(drop=True)
    want = daily_expected(db)
    assert list(got.columns) == ["orderdate", "sales", "runningsales"], f"#RunningSales must have the columns OrderDate, Sales, RunningSales. You have {list(got.columns)}."
    assert len(got) == 730, f"#RunningSales must have 730 rows. You have {len(got)}."
    assert np.allclose(got["runningsales"], want["sales"].cumsum()), "RunningSales is not the sum of Sales from the first day up to this day."


def test_tie_demo(db):
    got = money(tsql_run.table(db, "TieDemo"), "amount", "rundefault", "runrows").sort_values(["orderdate", "orderid"]).reset_index(drop=True)
    orders = money(tsql_run.table(db, "Orders"), "amount")
    want = orders[orders["orderdate"] <= pd.Timestamp("2024-01-03")].sort_values(["orderdate", "orderid"]).reset_index(drop=True)
    assert list(got.columns) == ["orderid", "orderdate", "amount", "rundefault", "runrows"], f"#TieDemo must have the columns OrderID, OrderDate, Amount, RunDefault, RunRows. You have {list(got.columns)}."
    assert len(got) == len(want) == 410, f"#TieDemo must have 410 rows (the orders of 3 days). You have {len(got)}."
    by_day = want.groupby("orderdate")["amount"].sum().cumsum()
    day_total = want["orderdate"].map(by_day)
    assert np.allclose(got["rundefault"], day_total), "RunDefault must use the default frame: SUM(Amount) OVER (ORDER BY OrderDate). Rows with the same date must show the same value."
    assert np.allclose(got["runrows"], want["amount"].cumsum()), "RunRows must grow on every row. Use ORDER BY OrderDate, OrderID and ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW."


def test_moving_7(db):
    got = money(tsql_run.table(db, "Moving7"), "sales", "moving7").sort_values("orderdate").reset_index(drop=True)
    want = daily_expected(db)
    roll = want["sales"].rolling(7, min_periods=1)
    assert list(got.columns) == ["orderdate", "sales", "daysinwindow", "moving7"], f"#Moving7 must have the columns OrderDate, Sales, DaysInWindow, Moving7. You have {list(got.columns)}."
    assert len(got) == 730, f"#Moving7 must have 730 rows. You have {len(got)}."
    assert got["daysinwindow"].tolist() == want["sales"].rolling(7, min_periods=1).count().astype(int).tolist(), "DaysInWindow must be 1, 2, 3, 4, 5, 6 and then 7. Count the rows in the same frame."
    assert np.allclose(got["moving7"], roll.sum()), "Moving7 must add the current day and the 6 days before it. Use ROWS BETWEEN 6 PRECEDING AND CURRENT ROW."


def _statement_with(text, table):
    """The statement of the student's code that saves #table (it has INTO #table)."""
    for statement in text.split(";"):
        if re.search(rf"\bINTO\s+#{table}\b", statement, re.IGNORECASE):
            return statement
    return ""


def test_frames_use_rows():
    if not tsql_run.is_written(WORK):
        raise tsql_run.NotWritten(f"NOT WRITTEN YET: write your code under the SETUP block in {WORK.name}.")
    code = tsql_run.code_after_setup(WORK.read_text(encoding="utf-8"))
    for table in ("RunningSales", "TieDemo", "Moving7"):
        statement = _statement_with(code, table)
        assert re.search(r"\bROWS\b", statement, re.IGNORECASE), (
            f"The query that saves #{table} must use ROWS in its frame, for example ROWS UNBOUNDED PRECEDING. "
            "The default frame is RANGE. It gives the same total to rows with the same date, and it is slower.")


def test_the_script_can_run_twice():
    con, _ = tsql_run.run(WORK)
    tsql_run.run(WORK, con)


def test_explain_it_back():
    words = tsql_run.explain_words(WORK)
    assert words >= 40, f"Write at least 40 words after -- EXPLAIN: in work.sql. You wrote {words}."


# ---- Step 5: the student's own problem, and the 4-line card
def test_step_5_my_problem():
    con = _my_con()

    def t(name):
        return tsql_run.table(con, name)

    try:
        got = t("Answer")
    except Exception:
        raise AssertionError("Step 5: save your result in a table named #Answer (SELECT ... INTO #Answer).")
    want = _expected(t)
    names = ['monthstart', 'sales', 'runningsales']
    assert list(got.columns) == names, f"Step 5: #Answer must have the columns MonthStart, Sales, RunningSales. You have {', '.join(got.columns)}."
    assert len(got) == len(want), f"Step 5: #Answer must have {len(want)} rows. You have {len(got)}. Check your filters and your joins."
    assert _tidy(got, names) == _tidy(want, names), f"Step 5: the row count is right, but some values are not. Read the request again."


def test_step_5_card():
    text = WORK.read_text(encoding="utf-8")
    for line in ("understand", "plan", "carry out", "look back"):
        found = re.findall(rf"^--[ \t]*CARD[ \t]+{line}:(.*)$", text, re.MULTILINE | re.IGNORECASE)
        assert found and len(found[-1].split()) >= 3, f"Step 5: write at least 3 words after '-- CARD {line}:' in work.sql."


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
    o = t("Orders").astype({"amount": float})
    d = pd.to_datetime(o["orderdate"])
    o = o[d.dt.year == 2024].assign(monthstart=d.dt.to_period("M").dt.to_timestamp())
    g = o.groupby("monthstart", as_index=False).agg(sales=("amount", "sum")).sort_values("monthstart")
    return g.assign(runningsales=g["sales"].cumsum())


def _my_con():
    return tsql_run.run(WORK)[0]
