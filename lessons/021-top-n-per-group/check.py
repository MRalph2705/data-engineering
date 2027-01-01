"""Check for lesson 021. Run it with: python go.py check"""
import re
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import sqlkit_run  # noqa: E402
import tsql_run  # noqa: E402

WORK = Path(__file__).parent / "work.sql"


@pytest.fixture(scope="module")
def db():
    return sqlkit_run.run(WORK).con


def code():
    return tsql_run.code_after_setup(WORK.read_text(encoding="utf-8")).upper()


def orders_sorted(db):
    orders = tsql_run.table(db, "Orders")
    orders["amount"] = orders["amount"].astype(float)
    return orders.sort_values(["customerid", "amount", "orderid"], ascending=[True, False, True]).reset_index(drop=True)


def test_top_with_row_number(db):
    got = tsql_run.table(db, "TopRN")
    got["amount"] = got["amount"].astype(float)
    got = got.sort_values(["customerid", "rowno"]).reset_index(drop=True)
    want = orders_sorted(db).groupby("customerid").head(3).reset_index(drop=True)
    assert list(got.columns) == ["customerid", "orderid", "amount", "rowno"], f"#TopRN must have the columns CustomerID, OrderID, Amount, RowNo. You have {list(got.columns)}."
    assert len(got) == 6000, f"#TopRN must have 6000 rows (3 for each of 2000 customers). You have {len(got)}."
    assert "ROW_NUMBER" in code(), "Step 1 must use ROW_NUMBER()."
    assert got["orderid"].tolist() == want["orderid"].tolist(), "#TopRN has the wrong orders. Order by Amount DESC, then OrderID, inside each customer. Tied Amounts need OrderID to break the tie."
    assert got["rowno"].tolist() == [1, 2, 3] * 2000, "RowNo must be 1, 2, 3 for each customer."


def test_top_with_apply(db):
    got = tsql_run.table(db, "TopApply")
    got["amount"] = got["amount"].astype(float)
    got = got.sort_values(["customerid", "amount", "orderid"], ascending=[True, False, True]).reset_index(drop=True)
    want = orders_sorted(db).groupby("customerid").head(3).reset_index(drop=True)
    assert list(got.columns) == ["customerid", "orderid", "amount"], f"#TopApply must have the columns CustomerID, OrderID, Amount. You have {list(got.columns)}."
    assert len(got) == 6000, f"#TopApply must have 6000 rows. You have {len(got)}."
    assert re.search(r"\bCROSS\s+APPLY\b", code()), "Step 2 must use CROSS APPLY with a SELECT TOP 3 inside."
    assert got["orderid"].tolist() == want["orderid"].tolist(), "#TopApply has the wrong orders. Inside the APPLY, order by Amount DESC, then OrderID."


def test_same_check(db):
    got = tsql_run.table(db, "SameCheck")
    assert list(got.columns) == ["diffrows"], f"#SameCheck must have one column named DiffRows. You have {list(got.columns)}."
    keys = ["customerid", "orderid", "amount"]
    one = tsql_run.table(db, "TopRN")[keys].astype({"amount": float}).drop_duplicates()
    two = tsql_run.table(db, "TopApply")[keys].astype({"amount": float}).drop_duplicates()
    both = one.merge(two, how="outer", on=keys, indicator=True)
    want = int((both["_merge"] != "both").sum())
    assert len(got) == 1, f"#SameCheck must have exactly one row. You have {len(got)}."
    assert int(got["diffrows"][0]) == want, f"DiffRows must be {want}, the number of rows that are in one of #TopRN and #TopApply and not in the other. You have {got['diffrows'].tolist()}."
    statement = ""
    for part in code().split(";"):
        if re.search(r"\bINTO\s+#SAMECHECK\b", part):
            statement = part
    assert "#TOPRN" in statement and "#TOPAPPLY" in statement, "Step 3 must compare #TopRN and #TopApply in SQL. Do not write the number by hand."


def test_top_with_ties(db):
    got = tsql_run.table(db, "TopTies")
    got["amount"] = got["amount"].astype(float)
    got = got.sort_values(["customerid", "rankno", "orderid"]).reset_index(drop=True)
    orders = orders_sorted(db)
    orders["rankno"] = orders.groupby("customerid")["amount"].rank(method="min", ascending=False).astype(int)
    want = orders[orders["rankno"] <= 3].sort_values(["customerid", "rankno", "orderid"]).reset_index(drop=True)
    assert list(got.columns) == ["customerid", "orderid", "amount", "rankno"], f"#TopTies must have the columns CustomerID, OrderID, Amount, RankNo. You have {list(got.columns)}."
    assert len(got) == 8000, f"#TopTies must have 8000 rows. You have {len(got)}. Use RANK, not ROW_NUMBER and not DENSE_RANK."
    assert got["orderid"].tolist() == want["orderid"].tolist(), "#TopTies has the wrong rows. Rank by Amount DESC inside each customer and keep RankNo <= 3."
    assert got["rankno"].tolist() == want["rankno"].tolist(), "RankNo is wrong. Tied rows must share the rank, and the next rank must skip (1, 1, 3, 3)."


def test_the_script_can_run_twice():
    run = sqlkit_run.run(WORK)
    sqlkit_run.run(WORK, run.con)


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
    names = ['country', 'orderid', 'amount']
    assert list(got.columns) == names, f"Step 5: #Answer must have the columns Country, OrderID, Amount. You have {', '.join(got.columns)}."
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
    o, c = t("Orders").astype({"amount": float}), t("Customers")
    o = o.merge(c[["customerid", "country"]], on="customerid")
    return o.sort_values(["amount", "orderid"], ascending=[False, True]).groupby("country").head(2)[["country", "orderid", "amount"]]


def _my_con():
    return sqlkit_run.run(WORK).con
