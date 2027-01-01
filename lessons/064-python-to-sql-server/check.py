"""Check for lesson 064. The SQLite part is practice. The pasted lines record the SQL Server run."""
import re
import sqlite3
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(HERE))
import pybasics_kit as kit  # noqa: E402
from data import BAD, FIRST, SECOND  # noqa: E402

WORK = HERE / "work.py"


def expected():
    """The table after FIRST then SECOND, computed with a plain dict."""
    table = {}
    for order_id, region, amount in FIRST + SECOND:
        table[order_id] = (region, amount)
    return len(table), sum(a for r, a in table.values() if r == "north")


def run(fn, *args):
    try:
        return fn(*args)
    except NotImplementedError:
        raise kit.NotWritten(f"NOT WRITTEN YET: {fn.__name__}")


@pytest.fixture()
def w():
    return kit.load_work(WORK)


@pytest.fixture()
def conn(w):
    con = sqlite3.connect(":memory:")
    con.execute("BEGIN")  # like pyodbc: the CREATE TABLE is inside a transaction until you commit
    run(w.create_tables, con)
    yield con
    con.close()


def count(conn):
    return conn.execute("SELECT COUNT(*) FROM [#Orders]").fetchone()[0]


def test_step_1_connection_string(w):
    text = run(w.connection_string, "localhost", "tempdb")
    assert isinstance(text, str), "connection_string must return text."
    parts = dict(p.split("=", 1) for p in text.split(";") if "=" in p)
    parts = {k.strip().lower(): v.strip() for k, v in parts.items()}
    want = {"driver": "{odbc driver 18 for sql server}", "server": "localhost", "database": "tempdb",
            "trusted_connection": "yes", "trustservercertificate": "yes"}
    for name, value in want.items():
        assert parts.get(name, "").lower() == value, f"Step 1: {name} must be {value}. You have {parts.get(name)!r}."
    assert "pwd" not in parts and "password" not in parts, "Step 1: do not put a password in the code."


def test_step_2_tables(conn):
    assert not conn.in_transaction, "Step 2: create_tables must end with conn.commit()."
    conn.rollback()
    assert count(conn) == 0, "Step 2: [#Orders] must exist and be empty after a rollback. Did you commit?"
    conn.execute("SELECT OrderID, Region, Amount FROM [#Stage]")
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO [#Orders] VALUES (1, 'north', -5)")
    conn.rollback()


def test_step_2_twice(w, conn):
    run(w.create_tables, conn)


def test_step_3_load_stage(w, conn):
    got = run(w.load_stage, conn, FIRST)
    assert got == 1000, f"Step 3: load_stage must return 1000 for FIRST. It gives {got!r}."
    assert conn.execute("SELECT COUNT(*) FROM [#Stage]").fetchone()[0] == 1000, "Step 3: [#Stage] must hold 1000 rows."
    conn.rollback()
    assert conn.execute("SELECT COUNT(*) FROM [#Stage]").fetchone()[0] == 0, "Step 3: do not commit inside load_stage."


def test_step_4_merge(w, conn):
    for rows in (FIRST, SECOND):
        conn.execute("DELETE FROM [#Stage]")
        conn.executemany("INSERT INTO [#Stage] VALUES (?, ?, ?)", rows)
        run(w.merge_stage, conn)
    assert count(conn) == 1100, f"Step 4: after FIRST and SECOND there must be 1100 rows. You have {count(conn)}."
    new = conn.execute("SELECT Amount FROM [#Orders] WHERE OrderID = 901").fetchone()[0]
    assert new == SECOND[0][2], f"Step 4: order 901 must have the new amount {SECOND[0][2]}. You have {new}. Update old rows."
    conn.rollback()
    assert count(conn) == 0, "Step 4: do not commit inside merge_stage."


def test_step_5_all_or_nothing(w, conn):
    run(w.load_all, conn, FIRST)
    run(w.load_all, conn, SECOND)
    run(w.load_all, conn, SECOND)
    conn.rollback()
    rows, north = expected()
    assert count(conn) == rows, f"Step 5: expected {rows} rows after a committed load. You have {count(conn)}."
    before = conn.execute("SELECT * FROM [#Orders] ORDER BY OrderID").fetchall()
    try:
        w.load_all(conn, BAD)
    except sqlite3.IntegrityError:
        pass
    else:
        pytest.fail("Step 5: load_all(conn, BAD) must raise the error again. Use raise after rollback.")
    conn.commit()  # a forgotten rollback would now keep the half load
    after = conn.execute("SELECT * FROM [#Orders] ORDER BY OrderID").fetchall()
    assert after == before, "Step 5: the failed load changed the table. Call conn.rollback() in except."


def test_step_6_region_total(w, conn):
    run(w.load_all, conn, FIRST)
    run(w.load_all, conn, SECOND)
    _, north = expected()
    got = run(w.region_total, conn, "north")
    assert got == north, f"Step 6: the north total must be {north}. You have {got!r}."
    evil = run(w.region_total, conn, "north' OR '1'='1")
    assert evil == 0, f"Step 6: odd input must give 0. It gives {evil!r}. Use a ? mark, not an f-string."


def test_live_run_on_sql_server(w):
    rows, north = expected()
    live = getattr(w, "LIVE_LINE", "").strip()
    assert live, "The practice part is correct. Now run it on SQL Server and paste the last line into LIVE_LINE."
    assert live == f"PASS live rows={rows} north={north}", f"LIVE_LINE is not a passing line from selftest.py: {live!r}"
    ssms = getattr(w, "SSMS_LINE", "").strip()
    assert ssms == f"PASS ssms rows={rows} north={north}", f"Run selftest.sql in SSMS and paste CopyThisLine into SSMS_LINE. You have {ssms!r}."


def test_card_and_explain():
    text = WORK.read_text(encoding="utf-8")
    for name in ("UNDERSTAND", "PLAN", "CARRY OUT", "LOOK BACK"):
        found = re.search(rf"^# {name}:(.*)$", text, re.MULTILINE)
        words = len(found.group(1).split()) if found else 0
        assert words >= 4, f"Card line {name}: write at least 4 words. You wrote {words}."
    words = kit.explain_words(WORK)
    assert words >= 20, f"After # EXPLAIN: answer both questions (20 words or more). You wrote {words}."
