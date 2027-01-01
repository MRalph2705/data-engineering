"""Check for lesson 007. Run it with: python go.py check"""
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

def test_step_1_select_into(run):
    con, ans = run
    f = kit.answer(ans, 1)
    kit.columns(f, 1, ["RowsNow"])
    kit.value(f, 1, "rowsnow", 5000)


def test_step_2_insert(run):
    con, ans = run
    f = kit.answer(ans, 2)
    kit.columns(f, 2, ["RowsNow"])
    kit.value(f, 2, "rowsnow", 5051)
    assert int(f["rowsnow"][0]) == 5051, "Step 2: 5000 copied rows + 1 new order + 50 orders of customer 101 = 5051."


def test_step_3_update(run):
    con, ans = run
    f = kit.answer(ans, 3)
    kit.columns(f, 3, ["Refunded"])
    o = kit.table(con, "Orders")
    want = int(((o["customerid"] <= 100) & (o["status"] == "returned")).sum())
    kit.value(f, 3, "refunded", want)
    kit.value(f, 3, "refunded", 500)


def test_step_4_delete(run):
    con, ans = run
    f = kit.answer(ans, 4)
    kit.columns(f, 4, ["RowsNow"])
    kit.value(f, 4, "rowsnow", 4501)
    assert (kit.table(con, "MyOrders")["status"] != "cancelled").all(), "Step 4: #MyOrders must have no cancelled order."


def test_step_5_update_amount_and_original_is_safe(run):
    con, ans = run
    f = kit.answer(ans, 5)
    kit.columns(f, 5, ["Changed"])
    kit.value(f, 5, "changed", 400)
    o = kit.table(con, "Orders")
    assert len(o) == 100000 and o["amount"].max() == 504.99, "Never change #Orders. Change only #MyOrders."
    m = kit.table(con, "MyOrders").merge(o, on="orderid", suffixes=("", "_o"))
    other = m[~((m["status_o"] == "shipped") & (m["customerid"] <= 10))]
    assert (other["amount"] == other["amount_o"]).all(), "Step 5: the UPDATE changed rows that it must not change. Check the WHERE."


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
    names = ['orderid', 'customerid', 'status', 'amount']
    assert list(got.columns) == names, f"Step 6: #Answer must have the columns OrderID, CustomerID, Status, Amount. You have {', '.join(got.columns)}."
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
    o = o[o["customerid"] <= 20].copy()
    o.loc[o["amount"] > 400, "status"] = "review"
    return o[o["status"] != "cancelled"][["orderid", "customerid", "status", "amount"]]


def _my_con():
    return kit.run_steps(WORK)[0]
