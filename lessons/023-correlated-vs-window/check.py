"""Check for lesson 023. Run it with: python go.py check"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).parent))
import sqlkit_run  # noqa: E402
import tsql_run  # noqa: E402

WORK = Path(__file__).parent / "work.sql"


@pytest.fixture(scope="module")
def db():
    return sqlkit_run.run(WORK).con


def code():
    return re.sub(r"\s+", " ", tsql_run.code_after_setup(WORK.read_text(encoding="utf-8")).upper())


def expected(db):
    sample = tsql_run.table(db, "Sample")
    sample["amount"] = sample["amount"].astype(float)
    sample = sample.sort_values(["customerid", "orderdate", "orderid"]).reset_index(drop=True)
    sample["avgbefore"] = sample.groupby("customerid")["amount"].transform(lambda s: s.expanding().mean().shift(1))
    return sample[["orderid", "avgbefore"]].sort_values("orderid").reset_index(drop=True)


def load(db, name):
    got = tsql_run.table(db, name)
    assert list(got.columns) == ["orderid", "avgbefore"], f"#{name} must have the columns OrderID, AvgBefore. You have {list(got.columns)}."
    got["avgbefore"] = got["avgbefore"].astype(float)
    return got.sort_values("orderid").reset_index(drop=True)


def same(got, want, label):
    assert len(got) == 5000, f"#{label} must have 5000 rows (one for each order of #Sample). You have {len(got)}."
    assert got["orderid"].tolist() == want["orderid"].tolist(), f"#{label} must have each OrderID of #Sample once."
    assert np.array_equal(got["avgbefore"].isna().to_numpy(), want["avgbefore"].isna().to_numpy()), \
        f"#{label}: AvgBefore must be NULL for the first order of each customer (100 rows) and only for those rows."
    mask = want["avgbefore"].notna().to_numpy()
    wrong = np.abs(got["avgbefore"].to_numpy()[mask] - want["avgbefore"].to_numpy()[mask]) > 0.011
    assert not wrong.any(), f"#{label}: AvgBefore is wrong in {int(wrong.sum())} rows. It is the average Amount of the EARLIER orders of the same customer, rounded to 2 decimals."


def test_correlated(db):
    got = load(db, "AvgCorrelated")
    assert re.search(r"\(\s*SELECT\s+ROUND\s*\(\s*AVG|\(\s*SELECT\s+AVG", code()), "Step 1 must use a correlated subquery: a (SELECT AVG(...) FROM #Sample ... WHERE ...) inside the SELECT list."
    same(got, expected(db), "AvgCorrelated")


def test_window(db):
    got = load(db, "AvgWindow")
    assert "OVER" in code() and "1 PRECEDING" in code(), "Step 2 must use AVG(Amount) OVER (... ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING)."
    same(got, expected(db), "AvgWindow")


def test_the_two_ways_are_equal(db):
    a, b = load(db, "AvgCorrelated"), load(db, "AvgWindow")
    assert a["avgbefore"].isna().tolist() == b["avgbefore"].isna().tolist(), "The two tables have NULL in different rows."
    assert np.allclose(a["avgbefore"].fillna(0), b["avgbefore"].fillna(0)), "The two tables give different averages."
    got = tsql_run.table(db, "DiffCount")
    assert list(got.columns) == ["diffrows"], f"#DiffCount must have one column named DiffRows. You have {list(got.columns)}."
    assert len(got) == 1 and int(got["diffrows"][0]) == 0, f"DiffRows must be 0. You have {got['diffrows'].tolist()}."
    assert "EXCEPT" in code() or "NOT EXISTS" in code() or "LEFT JOIN" in code(), "Step 3 must compare the two tables in SQL. Use EXCEPT, NOT EXISTS or a LEFT JOIN."


def test_the_script_can_run_twice():
    run = sqlkit_run.run(WORK)
    sqlkit_run.run(WORK, run.con)


def test_explain_it_back():
    words = tsql_run.explain_words(WORK)
    assert words >= 40, f"Write at least 40 words after -- EXPLAIN: in work.sql. You wrote {words}."


def test_measured_numbers_make_sense():
    """Optional. Only the relations are tested, never the size of a number. DuckDB cannot measure SQL Server reads."""
    m = sqlkit_run.measured(WORK)
    reads_c, reads_w = m.get("correlated_reads"), m.get("window_reads")
    if reads_c is None and reads_w is None:
        pytest.skip("MEASURED is empty. This is allowed. Run selftest.sql in SSMS and paste the numbers when you can.")
    assert reads_c is not None and reads_w is not None, "Fill in BOTH correlated_reads and window_reads, or leave both empty."
    assert reads_c > 0 and reads_w > 0, "A read count must be more than 0."
    if reads_w >= reads_c:   # advisory only: SQL Server 2017 often turns the subquery into a hash join (about 2 scans)
        import warnings
        warnings.warn(f"NOTE: window_reads = {reads_w} is not below correlated_reads = {reads_c}. This can happen on SQL Server 2017. "
                      "The optimiser can turn the subquery into a join, and the window plan adds worktable reads. Read the STATISTICS IO lines for #Sample.")
    for key in ("correlated_ms", "window_ms"):
        if m.get(key) is not None:
            assert m[key] >= 0, f"{key} must not be negative."


# ---- the Python counter (verified here, no SQL Server needed)
def test_counter_gives_the_same_answers_and_the_right_counts():
    import counter
    for customers, per in ((3, 4), (7, 5), (20, 10)):
        rows = counter.make_rows(customers, per)
        n = len(rows)
        a, scan = counter.correlated_scan(rows)
        b, indexed = counter.correlated_indexed(rows)
        c, one_pass = counter.window(rows)
        frame = pd.DataFrame(rows, columns=["id", "cust", "amt"]).sort_values(["cust", "id"])
        want = frame.groupby("cust")["amt"].transform(lambda s: s.expanding().mean().shift(1))
        want = dict(zip(frame["id"], want.round(2)))
        for got in (a, b, c):
            for key, value in want.items():
                assert (got[key] is None and pd.isna(value)) or abs(got[key] - value) < 0.0051, "the counter gives a wrong average"
        assert scan == n + n * n, "the no-index plan must touch n + n*n rows"
        assert indexed == n + n * per, "the indexed plan must touch n + n*(orders of one customer) rows"
        assert one_pass == n, "the window plan must touch each row once"


def test_the_numbers_in_the_readme_come_from_the_counter():
    import counter
    rows = counter.make_rows(3, 4)
    assert (counter.correlated_scan(rows)[1], counter.correlated_indexed(rows)[1], counter.window(rows)[1]) == (156, 60, 12)
    rows = counter.make_rows(100, 50)
    assert (counter.correlated_scan(rows)[1], counter.correlated_indexed(rows)[1], counter.window(rows)[1]) == (25005000, 255000, 5000)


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
    names = ['orderid', 'maxbefore']
    assert list(got.columns) == names, f"Step 6: #Answer must have the columns OrderID, MaxBefore. You have {', '.join(got.columns)}."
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
    s = t("Sample").astype({"amount": float}).sort_values(["customerid", "orderdate", "orderid"])
    best = s.groupby("customerid")["amount"].transform(lambda a: a.cummax().shift(1))
    return pd.DataFrame({"orderid": s["orderid"], "maxbefore": best})


def _my_con():
    return sqlkit_run.run(WORK).con
