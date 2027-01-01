"""The SQL test-out: 8 tasks, one for each of lessons 001 to 008.  python go.py testout

Both checkers compare the same totals of the tables #T1 to #T8. expected.json and selftest.sql
hold totals only, not answers. tools/make_testout.py writes them (teacher copy only).
"""
import json
import re
from pathlib import Path

import sqlbasics_kit as kit
import tsql_run

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "tools" / "testout"
WORK = ROOT / "testout" / "work.sql"
LESSON = {n: f"{n:03d}" for n in range(1, 9)}

INT, MONEY, DAY, TEXT = "int", "money", "day", "text"
COLUMNS = {
    1: [("OrderID", INT), ("CustomerID", INT), ("Amount", MONEY)],
    2: [("OrderID", INT), ("Amount", MONEY)],
    3: [("ShipmentID", INT), ("Carrier", TEXT)],
    4: [("CustomerID", INT), ("Orders", INT), ("TotalAmount", MONEY)],
    5: [("Country", TEXT), ("Orders", INT), ("TotalAmount", MONEY)],
    6: [("CustomerID", INT), ("TotalAmount", MONEY)],
    7: [("OrderID", INT), ("Status", TEXT), ("Amount", MONEY)],
    8: [("MonthStart", DAY), ("Label", TEXT), ("Orders", INT)],
}


def _value(name, kind):
    if kind == INT:
        return f"CAST([{name}] AS BIGINT)"
    if kind == MONEY:
        return f"CAST([{name}] AS DECIMAL(18, 2))"
    if kind == DAY:
        return f"CAST(DATEDIFF(DAY, '20000101', [{name}]) AS BIGINT)"
    # Text: the first 10 characters, each weighted by its position, plus the length. Case does not count.
    letters = " + ".join(f"{p} * UNICODE(LOWER(SUBSTRING(CONCAT([{name}], '..........'), {p}, 1)))" for p in range(1, 11))
    return f"CAST({letters} + 100000 * LEN([{name}]) AS BIGINT)"


def fingerprint_sql(task):
    """One SELECT that gives one text: the row count and a total of each column, also tied to column 1."""
    columns = COLUMNS[task]
    first = _value(*columns[0])
    parts = ["CONVERT(VARCHAR(40), COUNT(*))"]
    for name, kind in columns:
        value = _value(name, kind)
        total = f"CAST(SUM({value}) AS DECIMAL(28, 2))"
        tied = f"CAST(SUM({value} * {first}) AS DECIMAL(38, 2))"
        parts += [f"CONVERT(VARCHAR(40), COUNT([{name}]))", f"CONVERT(VARCHAR(40), {total})",
                  f"CONVERT(VARCHAR(40), {tied})"]
    separator = ", '|', "
    return f"SELECT CONCAT({separator.join(parts)}) AS F FROM #T{task}"


def blank_work():
    setup = kit.setup_block("shipments")
    return setup.rstrip("\n") + "\n" + (HERE / "tasks.sql").read_text(encoding="utf-8")


def results(path):
    """Run the file in the practice checker. Return {task: (True or False, message)}."""
    con, _ = tsql_run.run(path)
    want = json.loads((HERE / "expected.json").read_text())
    out = {}
    for task, columns in COLUMNS.items():
        try:
            got = [r[0] for r in con.execute(f"DESCRIBE T{task}").fetchall()]
        except Exception:
            out[task] = (False, f"there is no table #T{task} yet")
            continue
        names = [n for n, _ in columns]
        if [g.lower() for g in got] != [n.lower() for n in names]:
            out[task] = (False, f"the columns must be {', '.join(names)}. You have {', '.join(got)}")
            continue
        found = tsql_run.execute(con, fingerprint_sql(task), f"Task {task}", lint=False)[-1].iloc[0, 0]
        ok = found == want[str(task)]
        out[task] = (ok, "right" if ok else f"the rows or values are not right (you have {found.split('|')[0]} rows)")
    return out


def command(args, done, record, read_paste):
    action = args[0] if args else ""
    if not action:
        if not WORK.exists():
            WORK.parent.mkdir(exist_ok=True)
            WORK.write_text(blank_work(), encoding="utf-8")
        print("SQL test-out. Open testout/work.sql in SSMS. Run the SETUP block, then do the 8 tasks.")
        print("Do it alone, with no AI and no lesson open. Then type:  python go.py testout check")
        return 0
    if action == "check":
        if not WORK.exists():
            print("Start with:  python go.py testout")
            return 1
        try:
            found = results(WORK)
        except AssertionError as error:
            print(f"\n{error}")
            return 1
        for task, (ok, message) in found.items():
            print(f"  Task {task} (lesson {LESSON[task]}): {'PRACTICE PASS' if ok else 'NOT YET'} - {message}")
            if ok:
                record(done, LESSON[task], "practice")
        print("Practice only. Now run your work.sql in SSMS, then tools/testout/selftest.sql in the same window.")
        print("Then type:  python go.py testout ssms")
        return 0 if all(ok for ok, _ in found.values()) else 1
    if action == "ssms":
        text = read_paste(args[1] if len(args) > 1 else None).upper()
        passed = [int(n) for n in re.findall(r"TESTOUT T([1-8]) PASS\b", text)]
        for task in passed:
            record(done, LESSON[task], "tested-out")
        print("Recorded as tested out: " + (", ".join(LESSON[t] for t in passed) or "nothing"))
        return 0 if passed else 1
    print("Use: python go.py testout | testout check | testout ssms")
    return 1
