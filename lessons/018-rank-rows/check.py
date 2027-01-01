"""Check for lesson 018. Run it with: python go.py check"""
import re
import sys
from pathlib import Path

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


def test_latest_order(db):
    got = tsql_run.table(db, "LatestOrder").sort_values("customerid").reset_index(drop=True)
    orders = tsql_run.table(db, "Orders")
    want = (orders.sort_values(["orderdate", "orderid"]).groupby("customerid").tail(1)
            .sort_values("customerid").reset_index(drop=True))
    assert list(got.columns) == ["customerid", "orderid", "orderdate"], f"#LatestOrder must have the columns CustomerID, OrderID, OrderDate. You have {list(got.columns)}."
    assert len(got) == 2000, f"#LatestOrder must have 2000 rows (one per customer). You have {len(got)}."
    pd.testing.assert_frame_equal(got, want[["customerid", "orderid", "orderdate"]], check_dtype=False)


def test_top_three(db):
    got = tsql_run.table(db, "TopThree").sort_values(["rankno", "orderid"]).reset_index(drop=True)
    orders = tsql_run.table(db, "Orders")
    top = sorted(orders["amount"].unique(), reverse=True)[:3]
    want = orders[orders["amount"].isin(top)].copy()
    want["rankno"] = want["amount"].map({a: i + 1 for i, a in enumerate(top)})
    want = want.sort_values(["rankno", "orderid"]).reset_index(drop=True)
    assert list(got.columns) == ["orderid", "amount", "rankno"], f"#TopThree must have the columns OrderID, Amount, RankNo. You have {list(got.columns)}."
    assert len(got) == 6, f"#TopThree must have 6 rows. You have {len(got)}. Did you use DENSE_RANK?"
    assert got["orderid"].tolist() == want["orderid"].tolist(), "#TopThree must hold the 6 orders with the 3 highest Amount values. The OrderID values are not the right ones."
    assert got["rankno"].tolist() == want["rankno"].tolist(), "RankNo must be 1, 2 or 3 and must not skip a number when two orders have the same Amount. Use DENSE_RANK."


def test_the_script_can_run_twice():
    con, _ = tsql_run.run(WORK)
    tsql_run.run(WORK, con)


def test_explain_it_back():
    words = tsql_run.explain_words(WORK)
    assert words >= 25, f"Write at least 25 words after -- EXPLAIN: in work.sql. You wrote {words}."


# ---- Step 4: the student's own problem, and the 4-line card
def test_step_4_my_problem():
    con = _my_con()

    def t(name):
        return tsql_run.table(con, name)

    try:
        got = t("Answer")
    except Exception:
        raise AssertionError("Step 4: save your result in a table named #Answer (SELECT ... INTO #Answer).")
    want = _expected(t)
    names = ['customerid', 'orderid', 'orderdate']
    assert list(got.columns) == names, f"Step 4: #Answer must have the columns CustomerID, OrderID, OrderDate. You have {', '.join(got.columns)}."
    assert len(got) == len(want), f"Step 4: #Answer must have {len(want)} rows. You have {len(got)}. Check your filters and your joins."
    assert _tidy(got, names) == _tidy(want, names), f"Step 4: the row count is right, but some values are not. Read the request again."


def test_step_4_card():
    text = WORK.read_text(encoding="utf-8")
    for line in ("understand", "plan", "carry out", "look back"):
        found = re.findall(rf"^--[ \t]*CARD[ \t]+{line}:(.*)$", text, re.MULTILINE | re.IGNORECASE)
        assert found and len(found[-1].split()) >= 3, f"Step 4: write at least 3 words after '-- CARD {line}:' in work.sql."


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
    o, c = t("Orders"), t("Customers")
    o = o[o["customerid"].isin(c[c["country"] == "UK"]["customerid"])]
    return o.sort_values(["orderdate", "orderid"]).groupby("customerid").head(1)[["customerid", "orderid", "orderdate"]]


def _my_con():
    return tsql_run.run(WORK)[0]
