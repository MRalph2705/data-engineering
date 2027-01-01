"""Check for lesson 004. Run it with: python go.py check"""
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

def test_step_1_aggregates(run):
    con, ans = run
    f = kit.answer(ans, 1)
    kit.columns(f, 1, ["Orders", "TotalAmount", "AvgAmount", "MinAmount", "MaxAmount"])
    o = kit.table(con, "Orders")
    kit.value(f, 1, "orders", len(o))
    kit.value(f, 1, "totalamount", float(o["amount"].sum()))
    kit.value(f, 1, "avgamount", float(o["amount"].mean()), 0.01)
    kit.value(f, 1, "minamount", float(o["amount"].min()))
    kit.value(f, 1, "maxamount", float(o["amount"].max()))


def test_step_2_group_by(run):
    con, ans = run
    f = kit.answer(ans, 2)
    kit.columns(f, 2, ["Status", "Orders", "TotalAmount"])
    o = kit.table(con, "Orders")
    want = o.groupby("status")["amount"].agg(["count", "sum"])
    kit.rows(f, 2, len(want), "one row for each Status")
    for _, r in f.iterrows():
        assert int(r["orders"]) == want.loc[r["status"], "count"] and abs(float(r["totalamount"]) - float(want.loc[r["status"], "sum"])) < 0.01, \
            f"Step 2: the numbers for Status {r['status']} are wrong."


def test_step_3_two_columns(run):
    con, ans = run
    f = kit.answer(ans, 3)
    kit.columns(f, 3, ["CustomerID", "OrderYear", "Orders"])
    o = kit.table(con, "Orders")
    o = o[o["customerid"].isin([1, 2, 3])].copy()
    o["y"] = o["orderdate"].astype(str).str[:4].astype(int)
    want = o.groupby(["customerid", "y"]).size()
    kit.rows(f, 3, len(want), "3 customers and 2 years. Did you group by CustomerID and YEAR(OrderDate)?")
    for _, r in f.iterrows():
        assert int(r["orders"]) == want.loc[(int(r["customerid"]), int(r["orderyear"]))], \
            f"Step 3: customer {r['customerid']} in {r['orderyear']} must have {want.loc[(int(r['customerid']), int(r['orderyear']))]} orders."


def test_step_4_having(run):
    con, ans = run
    f = kit.answer(ans, 4)
    kit.columns(f, 4, ["CustomerID", "TotalAmount"])
    o = kit.table(con, "Orders")
    t = o[o["status"] == "shipped"].groupby("customerid")["amount"].sum()
    want = t[t > 13000]
    kit.rows(f, 4, len(want), "customers with a shipped total over 13000. Did you use HAVING?")
    assert sorted(f["customerid"]) == sorted(want.index), "Step 4: the CustomerID values are not the right ones."


def test_step_5_count_distinct(run):
    con, ans = run
    f = kit.answer(ans, 5)
    kit.columns(f, 5, ["Status", "Orders", "Customers"])
    o = kit.table(con, "Orders")
    o = o[o["amount"] > 500]
    kit.rows(f, 5, 3, "one row for each Status")
    for _, r in f.iterrows():
        part = o[o["status"] == r["status"]]
        assert (int(r["orders"]), int(r["customers"])) == (len(part), part["customerid"].nunique()), \
            f"Step 5: Status {r['status']} must have {len(part)} orders and {part['customerid'].nunique()} customers."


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
    names = ['customerid', 'orders', 'totalamount']
    assert list(got.columns) == names, f"Step 6: #Answer must have the columns CustomerID, Orders, TotalAmount. You have {', '.join(got.columns)}."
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
    g = o.groupby("customerid", as_index=False).agg(orders=("orderid", "count"), totalamount=("amount", "sum"))
    return g[g["totalamount"].round(2) > 13200]


def _my_con():
    return kit.run_steps(WORK)[0]
