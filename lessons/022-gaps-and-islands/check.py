"""Check for lesson 022. Run it with: python go.py check"""
import re
import sys
from datetime import timedelta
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


def days_by_user(db):
    logins = tsql_run.table(db, "Logins")
    logins["logindate"] = pd.to_datetime(logins["logindate"]).dt.date
    return {u: sorted(set(g["logindate"])) for u, g in logins.groupby("userid")}


def expected_islands(db):
    rows = []
    for user, days in days_by_user(db).items():
        start = prev = days[0]
        for d in days[1:]:
            if d - prev != timedelta(days=1):
                rows.append((user, start, prev, (prev - start).days + 1))
                start = d
            prev = d
        rows.append((user, start, prev, (prev - start).days + 1))
    return pd.DataFrame(rows, columns=["userid", "startdate", "enddate", "days"])


def expected_gaps(db):
    islands = expected_islands(db)
    rows = []
    for user, g in islands.groupby("userid"):
        g = g.sort_values("startdate").reset_index(drop=True)
        for i in range(1, len(g)):
            first = g["enddate"][i - 1] + timedelta(days=1)
            last = g["startdate"][i] - timedelta(days=1)
            rows.append((user, first, last, (last - first).days + 1))
    return pd.DataFrame(rows, columns=["userid", "gapstart", "gapend", "missingdays"])


def as_dates(frame, *columns):
    out = frame.copy()
    for c in columns:
        out[c] = pd.to_datetime(out[c]).dt.date
    return out


def test_setup_is_unchanged(db):
    logins = tsql_run.table(db, "Logins")
    assert len(logins) == 118, f"#Logins must have 118 rows. You have {len(logins)}. Do not edit the SETUP block."


def test_login_days(db):
    got = as_dates(tsql_run.table(db, "LoginDays"), "logindate").sort_values(["userid", "logindate"]).reset_index(drop=True)
    assert list(got.columns) == ["userid", "logindate"], f"#LoginDays must have the columns UserID, LoginDate. You have {list(got.columns)}."
    assert len(got) == 95, f"#LoginDays must have 95 rows (one for each user and day). You have {len(got)}. Remove the duplicates with DISTINCT."


def test_islands(db):
    got = as_dates(tsql_run.table(db, "Islands"), "startdate", "enddate").sort_values(["userid", "startdate"]).reset_index(drop=True)
    want = expected_islands(db).sort_values(["userid", "startdate"]).reset_index(drop=True)
    assert list(got.columns) == ["userid", "startdate", "enddate", "days"], f"#Islands must have the columns UserID, StartDate, EndDate, Days. You have {list(got.columns)}."
    assert len(got) == len(want) == 28, f"#Islands must have 28 rows. You have {len(got)}. Group by UserID and by the date minus the row number."
    assert got["startdate"].tolist() == want["startdate"].tolist(), "StartDate is wrong in at least one island."
    assert got["enddate"].tolist() == want["enddate"].tolist(), "EndDate is wrong in at least one island."
    assert got["days"].astype(int).tolist() == want["days"].tolist(), "Days is wrong. It is the number of days of the island, so EndDate minus StartDate plus 1."


def test_gaps(db):
    got = as_dates(tsql_run.table(db, "Gaps"), "gapstart", "gapend").sort_values(["userid", "gapstart"]).reset_index(drop=True)
    want = expected_gaps(db).sort_values(["userid", "gapstart"]).reset_index(drop=True)
    assert list(got.columns) == ["userid", "gapstart", "gapend", "missingdays"], f"#Gaps must have the columns UserID, GapStart, GapEnd, MissingDays. You have {list(got.columns)}."
    assert len(got) == len(want) == 25, f"#Gaps must have 25 rows. You have {len(got)}. A gap is a run of days between two logins. Do not add a gap after the last login."
    assert got["gapstart"].tolist() == want["gapstart"].tolist(), "GapStart is wrong. It is the first day WITHOUT a login, so the last login day plus 1."
    assert got["gapend"].tolist() == want["gapend"].tolist(), "GapEnd is wrong. It is the last day WITHOUT a login, so the next login day minus 1."
    assert got["missingdays"].astype(int).tolist() == want["missingdays"].tolist(), "MissingDays is wrong. It is the number of days from GapStart to GapEnd, both included."


def test_broken_islands(db):
    got = tsql_run.table(db, "BrokenIslands")
    assert list(got.columns) == ["brokencount"], f"#BrokenIslands must have one column named BrokenCount. You have {list(got.columns)}."
    logins = tsql_run.table(db, "Logins")
    logins["logindate"] = pd.to_datetime(logins["logindate"])
    logins = logins.sort_values(["userid", "logindate"]).reset_index(drop=True)
    logins["key"] = logins["logindate"] - pd.to_timedelta(logins.groupby("userid").cumcount() + 1, unit="D")
    want = len(logins[["userid", "key"]].drop_duplicates())
    assert len(got) == 1 and int(got["brokencount"][0]) == want, f"BrokenCount must be {want}: the number of groups when you run the trick on #Logins and keep the duplicates. You have {got['brokencount'].tolist()}."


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
    names = ['userid', 'startdate', 'days']
    assert list(got.columns) == names, f"Step 5: #Answer must have the columns UserID, StartDate, Days. You have {', '.join(got.columns)}."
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
    log = t("Logins")
    out = []
    for user, part in log.groupby("userid"):
        days = sorted(set(pd.to_datetime(part["logindate"])))
        runs = [[days[0], 1]]
        for previous, day in zip(days, days[1:]):
            if (day - previous).days == 1:
                runs[-1][1] += 1
            else:
                runs.append([day, 1])
        start, length = max(runs, key=lambda r: (r[1], -r[0].value))
        out.append((user, start, length))
    return pd.DataFrame(out, columns=["userid", "startdate", "days"])


def _my_con():
    return tsql_run.run(WORK)[0]
