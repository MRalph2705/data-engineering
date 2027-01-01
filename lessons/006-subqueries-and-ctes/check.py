"""Check for lesson 006. Run it with: python go.py check"""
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

def test_step_1_scalar_subquery(run):
    con, ans = run
    f = kit.answer(ans, 1)
    kit.columns(f, 1, ["AboveAverage"])
    o = kit.table(con, "Orders")
    kit.value(f, 1, "aboveaverage", int((o["amount"] > o["amount"].mean()).sum()))


def test_step_2_in_subquery(run):
    con, ans = run
    f = kit.answer(ans, 2)
    kit.columns(f, 2, ["CustomerID", "Country"])
    o = kit.table(con, "Orders")
    want = sorted(o[o["amount"] > 504.9]["customerid"].unique())
    assert sorted(f["customerid"]) == want, f"Step 2: you must see {len(want)} customers, each one once."
    assert list(f["customerid"]) == want, "Step 2: sort the rows with ORDER BY CustomerID."


def test_step_3_not_in(run):
    con, ans = run
    f = kit.answer(ans, 3)
    kit.columns(f, 3, ["NoBigOrder"])
    o = kit.table(con, "Orders")
    kit.value(f, 3, "nobigorder", 2000 - o[o["amount"] > 504.9]["customerid"].nunique())


def test_step_4_not_exists(run):
    con, ans = run
    f = kit.answer(ans, 4)
    kit.columns(f, 4, ["NoParcel"])
    kit.value(f, 4, "noparcel", 100000 - kit.table(con, "Shipments")["orderid"].nunique())


def test_step_5_correlated_subquery(run):
    con, ans = run
    f = kit.answer(ans, 5)
    kit.columns(f, 5, ["AboveOwnAverage"])
    o = kit.table(con, "Orders")
    own = o.groupby("customerid")["amount"].transform("mean").round(6)
    kit.value(f, 5, "aboveownaverage", int((o["amount"].astype(float).round(6) > own).sum()))


def test_step_6_derived_table(run):
    con, ans = run
    f = kit.answer(ans, 6)
    kit.columns(f, 6, ["AvgCustomerTotal"])
    kit.value(f, 6, "avgcustomertotal", kit.table(con, "Orders").groupby("customerid")["amount"].sum().mean(), 0.01)


def test_step_7_ctes(run):
    con, ans = run
    f = kit.answer(ans, 7)
    kit.columns(f, 7, ["AboveAverageCustomers"])
    t = kit.table(con, "Orders").groupby("customerid")["amount"].sum()
    kit.value(f, 7, "aboveaveragecustomers", int((t > t.mean()).sum()))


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
    names = ['customerid', 'total']
    assert list(got.columns) == names, f"Step 8: #Answer must have the columns CustomerID, Total. You have {', '.join(got.columns)}."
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
    o, c = t("Orders").astype({"amount": float}), t("Customers")
    g = o.groupby("customerid", as_index=False).agg(total=("amount", "sum"))
    uk = set(c[c["country"] == "UK"]["customerid"])
    return g[g["customerid"].isin(uk) & (g["total"] > g["total"].mean())]


def _my_con():
    return kit.run_steps(WORK)[0]
