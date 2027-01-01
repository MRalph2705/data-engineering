# 002 [WORK] Sorting and top: ORDER BY, TOP and DISTINCT
Part: SQL basics
Where: WORK (SQL Server 2017, temporary tables only)
Time: 2 to 3 blocks of 33:33 (an estimate, not measured)

## Goal
Put rows in a fixed order. Take only the first rows. Remove repeated values.

## Look first
A table has no built-in order. SQL Server can return the rows in any order, and the order can change. You must ask for an order if the order matters.

Open `work.sql` in SSMS. Select the SETUP block at the top and press F5. It builds the temporary tables `#Customers` and `#Orders`.

Highlight each query below, one at a time, and press F5.

```sql
SELECT COUNT(*) FROM #Orders;
SELECT COUNT(*) FROM #Orders WHERE CustomerID = 1;
```

You must see 100000 and then 50. Each customer has 50 orders.

## Build
You can stop after any step. Save with Ctrl and S, and continue in the next block.

Write all your code under the line `-- YOUR CODE STARTS HERE` in `work.sql`. Keep the `-- Step N` lines. Write your query under each one.

The last `SELECT` under a step is the answer that the checker reads.

### Step 1: Sort with ORDER BY
New idea: `ORDER BY` sorts the result. `ASC` means small to big and is the default. `DESC` means big to small. Study this small example.

```sql
SELECT Name, Score
FROM (VALUES ('Ann', 70), ('Raj', 90), ('Eve', 80), ('Tom', 90)) AS t(Name, Score)
ORDER BY Score DESC;
```

You must see Raj and Tom with 90, then Eve with 80, then Ann with 70.

1. Write a query on `#Orders` for `CustomerID = 1`. Show `OrderID` and `Amount`.
2. Add `ORDER BY Amount DESC`.
3. Run it. You must see 50 rows. The first Amount is 485.

`ORDER BY` is always the last part of the query. If you write a column that does not exist, you see `Invalid column name` (error 207).

### Step 2: Sort by more than one column
New idea: two rows can have the same value. This is a tie. A second sort column decides the order of a tie. Write the sort columns with commas.
In the small example, Raj and Tom tie at 90. This query puts Raj first because `Name` is the second key.

```sql
SELECT Name, Score
FROM (VALUES ('Ann', 70), ('Raj', 90), ('Eve', 80), ('Tom', 90)) AS t(Name, Score)
ORDER BY Score DESC, Name;
```

You must see Raj, Tom, Eve and Ann, in this order.

Each column has its own `ASC` or `DESC`. SQL Server sorts by the first column. It uses the next column only for a tie.

1. Write a query on `#Customers`. Show `CustomerID`, `Country` and `SignupDate`.
2. Sort by `Country`, then by `SignupDate` newest first, then by `CustomerID`.
3. Run it. You must see 2000 rows. The first row is CustomerID 361, France, 2023-12-28.

### Step 3: Take the first rows with TOP
New idea: `TOP 5` returns only the first 5 rows of the result. It comes right after `SELECT`.
`TOP` without `ORDER BY` gives 5 rows that SQL Server chooses. You must always write `ORDER BY` with `TOP`.

Two orders can have the same `Amount`. Then you must add `OrderID` as a second sort column. The 5 rows are then the same on every run.

```sql
SELECT TOP 2 Name, Score
FROM (VALUES ('Ann', 70), ('Raj', 90), ('Eve', 80), ('Tom', 90)) AS t(Name, Score)
ORDER BY Score DESC, Name;
```

You must see Raj and Tom.

1. Write a query on `#Orders`. Show `OrderID` and `Amount`.
2. Use `TOP 5` and sort by `Amount DESC`, then by `OrderID`.
3. Run it. You must see 5 rows. The first row is OrderID 27027 with Amount 504.99.

### Step 4: Remove repeated values with DISTINCT
New idea: `DISTINCT` returns each different row once. It comes right after `SELECT`.

```sql
SELECT DISTINCT Score FROM (VALUES ('Ann', 70), ('Raj', 90), ('Eve', 80), ('Tom', 90)) AS t(Name, Score) ORDER BY Score;
SELECT DISTINCT Status FROM #Orders ORDER BY Status;
```

You must see 70, 80 and 90. Then you must see cancelled, returned and shipped.

1. Write a query on `#Orders`. Show only `CustomerID`, once for each customer.
2. Keep only the orders with `Amount > 500`.
3. Sort by `CustomerID`.
4. Run it. You must see 499 rows. The first CustomerID is 14.

### Step 5: Put DISTINCT, TOP and ORDER BY together
New idea: the three parts work together. The order is `SELECT DISTINCT TOP 5`, then `FROM`, then `ORDER BY`.
SQL Server removes repeated values first. Then it sorts. Then it takes the first 5 rows.

1. Write a query on `#Orders` that shows only `Amount`.
2. Use `DISTINCT` and `TOP 5`. Sort by `Amount DESC`.
3. Run it. You must see 5 rows: 504.99, 504.98, 504.97, 504.96 and 504.95.

If you sort by a column that is not in the `SELECT` list, you see error 145. The message is `ORDER BY items must appear in the select list if SELECT DISTINCT is specified.` Add the column to the `SELECT` list, or sort by a column that is already there.

### Step 6: Your problem, from a blank space
This step has no instructions for the code. It is normal to feel stuck. Use the card.

**The request:** The returns desk wants the 10 newest returned orders. If two orders have the same date, take the higher OrderID first.

Save the result in `#Answer` with the columns `OrderID`, `OrderDate`. Start with `DROP TABLE IF EXISTS #Answer;`.
You must see 10 rows in `SELECT COUNT(*) FROM #Answer;`.

Fill the four card lines in `work.sql` before and after you write the code.

| Card line | Write |
|---|---|
| understand | What is one row of the result? Which columns? |
| plan | The small steps, in plain words. No code. |
| carry out | What you ran, and the row count that you saw. |
| look back | One check that shows the result is right. |

If you are stuck, do this in order.

1. Write the `SELECT` for one table with no filter. Run it.
2. Add ONE part. Run it again.
3. Find the step above that teaches the part you need.

## Explain it back
At the bottom of `work.sql`, write 2 to 4 sentences after `-- EXPLAIN:` in your own words. Answer these two questions. Write at least 25 words.

1. Why must you write `ORDER BY` when you use `TOP`?
2. Why do you add `OrderID` as a second sort column in Step 3?

## Check
Type `python go.py check` in the black window. The checker runs your file on a test copy of the data.
This checker is for practice only. It uses DuckDB, not SQL Server. It can accept code that SQL Server rejects.

The lesson passes only when `selftest.sql` shows `LESSON PASSED` on SQL Server.

1. Open a NEW query window in SSMS. Open `selftest.sql` in it.
2. In `work.sql`, copy everything under the line `-- YOUR CODE STARTS HERE`.
3. Paste it between the lines `-- PASTE START` and `-- PASTE END`.
4. Press F5. Look at the LAST two grids.

`FAIL` or `NOT RUN` tells you what to fix. A red error message is also useful. Read its first line.
