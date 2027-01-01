"""Check for lesson 020. Run it with: python go.py check"""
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


def tidy(frame, dates=(), money=()):
    out = frame.copy()
    for c in dates:
        out[c] = pd.to_datetime(out[c]).dt.normalize()
    for c in money:
        out[c] = out[c].astype(float)
    return out


def monthly_expected(db):
    orders = tidy(tsql_run.table(db, "Orders"), dates=["orderdate"], money=["amount"])
    orders["monthstart"] = orders["orderdate"].dt.to_period("M").dt.to_timestamp()
    month = orders.groupby("monthstart", as_index=False).agg(orders=("orderid", "count"), sales=("amount", "sum"))
    return month.sort_values("monthstart").reset_index(drop=True)


def same_floats(got, want, label):
    got, want = np.asarray(got, dtype=float), np.asarray(want, dtype=float)
    assert np.array_equal(np.isnan(got), np.isnan(want)), f"{label}: the NULL values are in the wrong rows. The first or the last row must be NULL."
    mask = ~np.isnan(want)
    assert np.allclose(got[mask], want[mask]), f"{label}: some values are wrong."


def test_monthly_sales(db):
    got = tidy(tsql_run.table(db, "MonthlySales"), dates=["monthstart"], money=["sales"]).sort_values("monthstart").reset_index(drop=True)
    want = monthly_expected(db)
    assert list(got.columns) == ["monthstart", "orders", "sales"], f"#MonthlySales must have the columns MonthStart, Orders, Sales. You have {list(got.columns)}."
    assert len(got) == 24, f"#MonthlySales must have 24 rows. You have {len(got)}. MonthStart must be the first day of the month."
    assert got["monthstart"].tolist() == want["monthstart"].tolist(), "MonthStart must be the first day of each month, for example 2024-01-01."
    assert got["orders"].tolist() == want["orders"].tolist(), "The Orders count of a month is wrong."
    assert np.allclose(got["sales"], want["sales"]), "The Sales sum of a month is wrong."


def test_monthly_change(db):
    got = tidy(tsql_run.table(db, "MonthlyChange"), dates=["monthstart"], money=["sales", "prevsales", "change"]).sort_values("monthstart").reset_index(drop=True)
    want = monthly_expected(db)
    assert list(got.columns) == ["monthstart", "sales", "prevsales", "change"], f"#MonthlyChange must have the columns MonthStart, Sales, PrevSales, Change. You have {list(got.columns)}."
    assert len(got) == 24, f"#MonthlyChange must have 24 rows. You have {len(got)}."
    same_floats(got["prevsales"], want["sales"].shift(1), "PrevSales")
    same_floats(got["change"], want["sales"].diff(), "Change (Sales minus PrevSales)")


def test_monthly_around(db):
    got = tidy(tsql_run.table(db, "MonthlyAround"), dates=["monthstart"], money=["sales", "nextsales", "saleslastyear"]).sort_values("monthstart").reset_index(drop=True)
    want = monthly_expected(db)
    assert list(got.columns) == ["monthstart", "sales", "nextsales", "saleslastyear"], f"#MonthlyAround must have the columns MonthStart, Sales, NextSales, SalesLastYear. You have {list(got.columns)}."
    same_floats(got["nextsales"], want["sales"].shift(-1), "NextSales (use LEAD)")
    same_floats(got["saleslastyear"], want["sales"].shift(12), "SalesLastYear (use LAG with an offset of 12)")


def test_order_gaps(db):
    got = tidy(tsql_run.table(db, "OrderGaps"), dates=["orderdate", "prevorderdate"]).sort_values(["customerid", "orderdate", "orderid"]).reset_index(drop=True)
    orders = tidy(tsql_run.table(db, "Orders"), dates=["orderdate"]).sort_values(["customerid", "orderdate", "orderid"]).reset_index(drop=True)
    assert list(got.columns) == ["customerid", "orderid", "orderdate", "prevorderdate", "dayssinceprev"], f"#OrderGaps must have the columns CustomerID, OrderID, OrderDate, PrevOrderDate, DaysSincePrev. You have {list(got.columns)}."
    assert len(got) == 100000, f"#OrderGaps must have 100000 rows (one for each order). You have {len(got)}."
    prev = orders.groupby("customerid")["orderdate"].shift(1)
    assert int(got["prevorderdate"].isna().sum()) == 2000, f"PrevOrderDate must be NULL for the first order of each customer: 2000 rows. You have {int(got['prevorderdate'].isna().sum())}. Did you use PARTITION BY CustomerID?"
    assert got["prevorderdate"].equals(prev) or (got["prevorderdate"].fillna(pd.Timestamp(0)) == prev.fillna(pd.Timestamp(0))).all(), "PrevOrderDate is wrong. It must be the date of the order before this one for the SAME customer."
    days = (orders["orderdate"] - prev).dt.days
    same_floats(got["dayssinceprev"], days, "DaysSincePrev (DATEDIFF in days)")


def test_cross_customer(db):
    got = tsql_run.table(db, "CrossCustomer")
    assert list(got.columns) == ["crossrows"], f"#CrossCustomer must have one column named CrossRows. You have {list(got.columns)}."
    orders = tidy(tsql_run.table(db, "Orders"), dates=["orderdate"]).sort_values(["orderdate", "orderid"]).reset_index(drop=True)
    want = int((orders["customerid"].shift(1).notna() & (orders["customerid"].shift(1) != orders["customerid"])).sum())
    assert len(got) == 1 and int(got["crossrows"][0]) == want, f"CrossRows must be {want}: LAG(CustomerID) over ALL orders (no PARTITION BY), ordered by OrderDate, OrderID, counted where it differs from CustomerID. You have {got['crossrows'].tolist()}."


def test_the_script_can_run_twice():
    con, _ = tsql_run.run(WORK)
    tsql_run.run(WORK, con)


def test_explain_it_back():
    words = tsql_run.explain_words(WORK)
    assert words >= 40, f"Write at least 40 words after -- EXPLAIN: in work.sql. You wrote {words}."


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
    names = ['monthstart', 'sales', 'change']
    assert list(got.columns) == names, f"Step 6: #Answer must have the columns MonthStart, Sales, Change. You have {', '.join(got.columns)}."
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
    o = t("Orders").astype({"amount": float})
    o["monthstart"] = pd.to_datetime(o["orderdate"]).dt.to_period("M").dt.to_timestamp()
    g = o.groupby("monthstart", as_index=False).agg(sales=("amount", "sum")).sort_values("monthstart")
    g["change"] = g["sales"].diff()
    return g[g["change"] < 0]


def _my_con():
    return tsql_run.run(WORK)[0]
