"""Helpers for the SQL basics lessons (001 to 008). Nothing here depends on a lesson number.

    setup_block("shipments")      the standard SETUP block plus extra practice tables
    run_steps(path)               run work.sql step by step and return the answer of each step

A step starts at a line  -- Step N  in work.sql. The LAST statement that returns rows inside a step is
the answer of that step. The student can run other queries in the same step before it.
This module tests LOGIC on DuckDB through sqlglot. It does not test SQL Server behaviour.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402
import tsql_run  # noqa: E402

SHIPMENTS = """
-- Extra table: #Shipments (one row per parcel. Some orders have no parcel and some have two).
DROP TABLE IF EXISTS #Shipments;

SELECT OrderID * 10 AS ShipmentID,
       OrderID,
       DATEADD(DAY, 2, OrderDate) AS ShipDate,
       CASE OrderID % 3 WHEN 0 THEN NULL WHEN 1 THEN 'DHL' ELSE 'UPS' END AS Carrier,
       CASE WHEN OrderID % 4 = 0 THEN NULL ELSE CAST((OrderID % 9) * 0.75 AS DECIMAL(10, 2)) END AS ExtraFee
INTO #Shipments
FROM #Orders
WHERE Status = 'shipped'
UNION ALL
SELECT OrderID * 10 + 1, OrderID, DATEADD(DAY, 5, OrderDate), 'UPS', CAST(1.50 AS DECIMAL(10, 2))
FROM #Orders
WHERE Status = 'shipped' AND OrderID % 20 = 2;
"""

CONTACTS = """
-- Extra table: #Contacts (one row per customer, with text columns).
DROP TABLE IF EXISTS #Contacts;

SELECT CustomerID, FirstName, LastName,
       LOWER(CONCAT(FirstName, '.', LastName, CustomerID, '@', Domain)) AS Email,
       CASE WHEN CustomerID % 100 = 0 THEN 'unknown' ELSE CONVERT(VARCHAR(10), SignupDate, 23) END AS SignupText
INTO #Contacts
FROM (
    SELECT CustomerID, SignupDate,
           CASE CustomerID % 4 WHEN 0 THEN 'Anna' WHEN 1 THEN 'Raj' WHEN 2 THEN 'Eve' ELSE 'Tom' END AS FirstName,
           CASE CustomerID % 3 WHEN 0 THEN 'Smith' WHEN 1 THEN 'Khan' ELSE 'Lopez' END AS LastName,
           CASE CustomerID % 7 WHEN 0 THEN 'school.edu' WHEN 1 THEN 'work.org' WHEN 2 THEN 'work.org' ELSE 'mail.com' END AS Domain
    FROM #Customers
) AS x;
"""

EXTRAS = {"shipments": SHIPMENTS, "contacts": CONTACTS}


def setup_block(*extras):
    """The standard SETUP block from datasets.py, with extra tables added before SETUP-END."""
    base = datasets.ORDERS
    head, tail = base.rsplit("-- SETUP-END", 1)
    return head.rstrip("\n") + "\n" + "".join(EXTRAS[name] for name in extras) + "-- SETUP-END" + tail


STEP = re.compile(r"^--[ \t]*Step[ \t]+(\d+)\b", re.MULTILINE)


def split_steps(text):
    """Return (setup_text, {step_number: text}). The setup text ends at the SETUP-END line."""
    match = re.search(r"--[ \t]*SETUP-END[^\n]*\n", text)
    setup, rest = (text[:match.end()], text[match.end():]) if match else ("", text)
    marks = list(STEP.finditer(rest))
    steps = {}
    for i, mark in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(rest)
        steps[int(mark.group(1))] = rest[mark.start():end]
    return setup, steps


def _execute(con, text, label, lint=True):
    """Run every statement of one piece of the file. Return the result of the last row-returning statement."""
    results = tsql_run.execute(con, text, label, lint=lint)
    if not results:
        return None
    last = results[-1]
    last.columns = [c.lower() for c in last.columns]
    return last


def run_steps(path, con=None):
    """Run work.sql. Return (con, {step: DataFrame or None}). A blank file raises NotWritten."""
    path = Path(path)
    if not tsql_run.is_written(path):
        raise tsql_run.NotWritten(f"NOT WRITTEN YET: write your code under the SETUP block in {path.name}.")
    text = path.read_text(encoding="utf-8")
    setup, steps = split_steps(text)
    con = con or tsql_run.connect()
    _execute(con, setup, f"The SETUP block in {path.name}", lint=False)
    answers = {}
    for number in sorted(steps):
        answers[number] = _execute(con, steps[number], f"Step {number} in {path.name}")
    return con, answers


def answer(answers, step):
    """The answer frame of a step, or a plain message when the student wrote no SELECT there."""
    frame = answers.get(step)
    if frame is None:
        raise AssertionError(f"Step {step}: write a SELECT under the line '-- Step {step}'. "
                             f"Keep the '-- Step {step}' line. The last SELECT in the step is your answer.")
    return frame


def day(series):
    """Dates as text 'YYYY-MM-DD'. SQL Server has a DATE type. The stand-in can show a time of day."""
    return series.astype(str).str[:10]


def table(con, name):
    return tsql_run.table(con, name)


def columns(frame, step, want):
    """Fail in plain words when the column names are not the ones the README asks for."""
    got = list(frame.columns)
    want = [w.lower() for w in want]
    assert got == want, f"Step {step}: the columns must be {', '.join(want)} in this order. You have {', '.join(got) or 'none'}."


def rows(frame, step, want, what):
    assert len(frame) == want, f"Step {step}: you must see {want} rows ({what}). You have {len(frame)}."


def value(frame, step, name, want, tol=0.005):
    """One number in the first row, compared with a small tolerance."""
    assert name in frame.columns, f"Step {step}: the result needs a column named {name}. You have {', '.join(frame.columns)}."
    got = frame[name].iloc[0]
    assert abs(float(got) - float(want)) <= tol, f"Step {step}: {name} must be {want}. You have {got}."
