"""Check for lesson 008. Run it with: python go.py check"""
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

def test_step_1_date_parts(run):
    con, ans = run
    f = kit.answer(ans, 1)
    kit.columns(f, 1, ["OrderYear", "OrderMonth", "Orders"])
    o = kit.table(con, "Orders")
    want = o.assign(y=o["orderdate"].dt.year, m=o["orderdate"].dt.month).groupby(["y", "m"]).size()
    kit.rows(f, 1, len(want), "each year and month once")
    assert [int(x) for x in f["orders"]] == [int(x) for x in want.tolist()], "Step 1: the counts or the order are wrong."


def test_step_2_dateadd(run):
    con, ans = run
    f = kit.answer(ans, 2)
    kit.columns(f, 2, ["LastThirtyDays"])
    o = kit.table(con, "Orders")
    d = kit.day(o["orderdate"])
    kit.value(f, 2, "lastthirtydays", int(((d >= "2025-06-01") & (d < "2025-07-01")).sum()))


def test_step_3_month_start(run):
    con, ans = run
    f = kit.answer(ans, 3)
    kit.columns(f, 3, ["MonthStart", "Orders"])
    kit.rows(f, 3, 24, "24 months")
    assert kit.day(f["monthstart"]).iloc[0] == "2024-01-01" and int(f["orders"].iloc[0]) == 4246, "Step 3: January 2024 must have 4246 orders."


def test_step_4_left_and_len(run):
    con, ans = run
    f = kit.answer(ans, 4)
    kit.columns(f, 4, ["CustomerID", "Short", "EmailLength"])
    c = kit.table(con, "Contacts")
    want = c[c["email"].str.len() > 22]
    kit.rows(f, 4, len(want), "contacts with an email longer than 22 characters")
    got = f.set_index("customerid")
    assert (got["short"].astype(str).str.strip() == want.set_index("customerid")["lastname"].str[:3]).all(), "Step 4: Short must be the first 3 letters of LastName."
    assert (got["emaillength"].astype(int) == want.set_index("customerid")["email"].str.len()).all(), "Step 4: EmailLength must be LEN(Email)."


def test_step_5_split_email(run):
    con, ans = run
    f = kit.answer(ans, 5)
    kit.columns(f, 5, ["CustomerID", "Email", "UserName", "Domain"])
    kit.rows(f, 5, 2000, "every contact")
    c = kit.table(con, "Contacts").set_index("customerid")
    got = f.set_index("customerid")
    want_user = c["email"].str.split("@").str[0]
    want_domain = c["email"].str.split("@").str[1]
    assert (got["username"].astype(str).str.strip() == want_user).all(), "Step 5: UserName must be the text before the @."
    assert (got["domain"].astype(str).str.strip() == want_domain).all(), "Step 5: Domain must be the text after the @."


def test_step_6_concat(run):
    con, ans = run
    f = kit.answer(ans, 6)
    kit.columns(f, 6, ["CustomerID", "FullName"])
    kit.rows(f, 6, 3, "contacts 1, 2 and 3")
    c = kit.table(con, "Contacts").set_index("customerid")
    for _, r in f.iterrows():
        want = f"{c.loc[r['customerid'], 'firstname']} {c.loc[r['customerid'], 'lastname']}"
        assert str(r["fullname"]).strip() == want, f"Step 6: FullName of customer {r['customerid']} must be {want}. You have {r['fullname']}."


def test_step_7_like(run):
    con, ans = run
    f = kit.answer(ans, 7)
    kit.columns(f, 7, ["CustomerID", "Email"])
    c = kit.table(con, "Contacts")
    want = c[c["email"].str.endswith("@work.org") & c["lastname"].str.startswith("K")]
    kit.rows(f, 7, len(want), "work.org emails with a last name that starts with K")
    assert sorted(f["email"]) == sorted(want["email"]), "Step 7: the Email values are not the right ones."


def test_step_8_try_convert(run):
    con, ans = run
    f = kit.answer(ans, 8)
    kit.columns(f, 8, ["CustomerID", "SignupText", "SignupDate"])
    c = kit.table(con, "Contacts")
    want = sorted(c[c["signuptext"] == "unknown"]["customerid"])
    assert sorted(f["customerid"]) == want, f"Step 8: you must see the {len(want)} customers whose SignupText is unknown."
    assert f["signupdate"].isna().all(), "Step 8: SignupDate must be NULL for these rows."


def test_step_9_convert_optional(run):
    con, ans = run
    if ans.get(9) is None:
        pytest.skip("Step 9 is optional.")
    f = ans[9]
    kit.columns(f, 9, ["OrderID", "IsoDate"])
    kit.rows(f, 9, 3, "orders 1, 2 and 3")
    got = dict(zip(f["orderid"], f["isodate"].astype(str).str.strip()))
    assert got == {1: "2024-01-02", 2: "2024-01-03", 3: "2024-01-04"}, "Step 9: IsoDate must be year-month-day, for example 2024-01-02."


def test_the_script_can_run_twice():
    con, _ = kit.run_steps(WORK)
    kit.run_steps(WORK, con)


def test_explain_it_back():
    words = tsql_run.explain_words(WORK)
    assert words >= 25, f"Write at least 25 words after -- EXPLAIN: in work.sql. You wrote {words}."


# ---- Step 10: the student's own problem, and the 4-line card
def test_step_10_my_problem():
    con = _my_con()

    def t(name):
        return tsql_run.table(con, name)

    try:
        got = t("Answer")
    except Exception:
        raise AssertionError("Step 10: save your result in a table named #Answer (SELECT ... INTO #Answer).")
    want = _expected(t)
    names = ['monthstart', 'orders']
    assert list(got.columns) == names, f"Step 10: #Answer must have the columns MonthStart, Orders. You have {', '.join(got.columns)}."
    assert len(got) == len(want), f"Step 10: #Answer must have {len(want)} rows. You have {len(got)}. Check your filters and your joins."
    assert _tidy(got, names) == _tidy(want, names), f"Step 10: the row count is right, but some values are not. Read the request again."


def test_step_10_card():
    text = WORK.read_text(encoding="utf-8")
    for line in ("understand", "plan", "carry out", "look back"):
        found = re.findall(rf"^--[ \t]*CARD[ \t]+{line}:(.*)$", text, re.MULTILINE | re.IGNORECASE)
        assert found and len(found[-1].split()) >= 3, f"Step 10: write at least 3 words after '-- CARD {line}:' in work.sql."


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
    d = pd.to_datetime(o["orderdate"])
    d = d[(o["status"] == "returned") & (d.dt.year == 2025)]
    g = d.dt.to_period("M").dt.to_timestamp().value_counts()
    return pd.DataFrame({"monthstart": g.index, "orders": g.values})


def _my_con():
    return kit.run_steps(WORK)[0]
