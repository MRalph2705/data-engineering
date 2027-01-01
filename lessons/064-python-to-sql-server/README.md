# 064 [HOME] Python to SQL Server with pyodbc
Part: Python and SQL Server
Where: HOME (your own computer with your own SQL Server, never a work server)
Time: 60 minutes

## Goal
Load rows from Python into SQL Server safely. Safe means three things. A second run changes nothing. A failure leaves no half load. Input text cannot change your SQL.

## Look first
`pyodbc` is a Python package that talks to a database through an ODBC driver. An ODBC driver is the program that carries SQL to the server.

Your functions receive a connection, named `conn`. The check gives them a SQLite connection. SQLite is a small database inside Python. It accepts the same `?` marks as pyodbc.
SQLite is only for practice. Your lesson passes only after your code ran on SQL Server.

Open a black window in this lesson folder. Type `py` and then these lines.

```python
from data import FIRST, SECOND, BAD
len(FIRST), len(SECOND), len(BAD)
FIRST[0]
```

You must see `(1000, 200, 2)` and then `(1, 'north', 2)`. Each row is an order number, a region and an amount.
`SECOND` repeats 100 orders from `FIRST` with a new amount, and adds 100 new orders. `BAD` holds one good change and one negative amount.

Install two things on your own computer. This needs administrator rights there.

1. Install ODBC Driver 18 for SQL Server from the Microsoft website.
2. Type `py -m pip install pyodbc` in the black window.

## Build
Write your code in `work.py`. Before Step 1, fill the UNDERSTAND and PLAN lines of the card.
Keep a second black window in the course folder. After each step, type `py go.py check 064` there.
The message then names the next step.

### Step 1: The connection string
New idea: a connection string is one text with `name=value` pairs. A semicolon ends each pair.

Driver 18 encrypts the connection by default. A home server usually has a certificate that your computer does not trust.
`TrustServerCertificate=yes` skips that test. Use it only on your own computer.
Source: https://learn.microsoft.com/en-us/troubleshoot/sql/database-engine/connect/certificate-chain-not-trusted (page updated 2026-09-03).

1. Write `connection_string(server, database)`.
2. Use these names: `Driver`, `Server`, `Database`, `Trusted_Connection`, `TrustServerCertificate`.
3. Set `Driver` to `{ODBC Driver 18 for SQL Server}` and the last two to `yes`.

You must see the check stop naming `connection_string`. `Trusted_Connection=yes` means that Windows signs you in, so the code holds no password.

### Step 2: Create two temporary tables
New idea: run a `CREATE TABLE` with no `?` marks. A temporary table made inside a call with parameters can disappear when the call ends.
Source: https://groups.google.com/g/pyodbc/c/bCLrgYmvI1c (a forum answer, read on 2027-01-01).

Write the names with square brackets, `[#Stage]` and `[#Orders]`. SQL Server and SQLite both accept this form.
A stage table receives the new rows first. The real table changes only after that.

1. Write `create_tables(conn)`. Drop each table if it exists. Use `DROP TABLE IF EXISTS`.
2. Give both tables the columns `OrderID INT NOT NULL PRIMARY KEY`, `Region VARCHAR(10) NOT NULL`, `Amount INT NOT NULL`.
3. In `[#Orders]` only, write `Amount INT NOT NULL CHECK (Amount >= 0)`.
4. End with `conn.commit()`.

You must see the check move to `load_stage`. Without the commit, a later rollback also removes the tables.

### Step 3: Send many rows with parameters
New idea: a `?` mark is a place for a value. The driver sends the value apart from the SQL text.

Study this example on another table.

```python
cursor = conn.cursor()
cursor.executemany("INSERT INTO [#Colour] (Name) VALUES (?)", [("red",), ("blue",)])
```

1. Write `load_stage(conn, rows)`. Insert all rows into `[#Stage]` with `executemany`.
2. Return the number of rows. Do not commit here.

You must see `load_stage` give 1000 for `FIRST`.

### Step 4: Update old rows, then insert new rows
New idea: two statements make a load that you can repeat.

1. Write `merge_stage(conn)`. First `UPDATE` the rows of `[#Orders]` that have the same `OrderID` in `[#Stage]`.
2. Then `INSERT` the rows of `[#Stage]` that are not in `[#Orders]`. Use `NOT EXISTS`.
3. Do not commit here.

You must see 1100 rows after `FIRST` and then `SECOND`. The amount of order 901 must be the new one.

### Step 5: All or nothing
New idea: a transaction is a group of changes. `commit` keeps all of them. `rollback` removes all of them.

An error in one statement does not always remove the statements before it. You must call `rollback` yourself.

1. Write `load_all(conn, rows)`. Delete all rows of `[#Stage]` first.
2. Call `load_stage` and `merge_stage`, then `conn.commit()`.
3. Put these lines in `try`. In `except`, call `conn.rollback()` and then `raise`.

If you see `UNIQUE constraint failed: #Stage.OrderID`, you did not delete the old stage rows.

You must see that `load_all(conn, BAD)` raises an error and that the table does not change. Run `load_all(conn, SECOND)` twice. The count stays 1100.

### Step 6: A question with input from a person
New idea: never build SQL with an f-string from input. Use a `?` mark.

1. Write `region_total(conn, region)`. Return the sum of `Amount` for the region as an `int`.
2. Return 0 for a region with no rows.

You must see 0 for the text `north' OR '1'='1`. With an f-string, that text returns the total of all regions.

## Run it on SQL Server
The check cannot see SQL Server. This part decides whether you pass.

1. Start your own SQL Server.
2. Type `py selftest.py localhost` in this folder. For SQL Server Express, type `py selftest.py localhost\SQLEXPRESS`.
3. Copy the last line into `LIVE_LINE` in `work.py`.
4. Open `selftest.sql` in SSMS. Type your two numbers from `LIVE_LINE` into the top lines. Press F5.
5. Copy the text in the column `CopyThisLine` into `SSMS_LINE` in `work.py`.

You must see lines that start with `PASS`. A line with `FAIL` names the step to fix. `NOT RUN` means that the test did not happen.

## Explain it back
After `# EXPLAIN:` in `work.py`, write 2 to 4 sentences. Why is the stage table emptied first? Why is `rollback` needed after a failed `INSERT`?
Then fill the CARRY OUT and LOOK BACK lines of the card.

## Check
Type `py go.py check 064`. The SQLite part is practice. The two pasted lines record the SQL Server run.
