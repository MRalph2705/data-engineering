# 018 [WORK] Rank rows: ROW_NUMBER, RANK and DENSE_RANK
Part: SQL
Where: WORK (SQL Server 2017, temporary tables only)
Time: 2 to 3 blocks of 33:33 (an estimate, not measured)

## Goal
Number the rows inside each group. Use the numbers to keep the first row of each group and to find the top values.

## Look first
Open `work.sql` in SSMS. Select the SETUP block at the top and press F5. It builds two temporary tables, `#Customers` and `#Orders`.
Highlight each query below, one at a time, and press F5.

```sql
SELECT COUNT(*) FROM #Orders;
SELECT COUNT(*) FROM #Orders WHERE CustomerID = 1;
```

You must see 100000 and then 50. Each customer has 50 orders.

## Build
You can stop after any step. Save with Ctrl and S, and continue in the next block.

Write all your code under the line `-- YOUR CODE STARTS HERE` in `work.sql`.
From this lesson on, the checker reads the temporary tables that you save (`#LatestOrder` and `#TopThree`). It does not read the last `SELECT` of each step. In lessons 001 to 017 it read the last `SELECT` of each step.

### Step 1: Number the orders of one customer
New idea: `ROW_NUMBER() OVER (ORDER BY ...)` gives each row a number: 1, 2, 3 and so on. Study this small example first.

```sql
SELECT Name, Score, ROW_NUMBER() OVER (ORDER BY Score DESC) AS RowNo
FROM (VALUES ('Ann', 70), ('Raj', 90), ('Eve', 80)) AS t(Name, Score);
```

You must see Raj with 1, Eve with 2 and Ann with 3.

1. Write a query on `#Orders` for `CustomerID = 1`. Show `OrderID`, `OrderDate` and a `RowNo` column.
2. Number the rows with the newest order first. Use `OrderDate DESC, OrderID DESC`.
3. Run it. You must see 50 rows. RowNo 1 is OrderID 100000.

### Step 2: Keep the newest order of every customer
New idea: `PARTITION BY CustomerID` starts the numbering again for each customer. Then you keep only the rows where `RowNo = 1`.
A `WHERE` clause cannot use a window function in the same `SELECT`. Put the numbering in a CTE (a named step with `WITH`) or in a subquery in `FROM`. Filter in the next step.

1. Build the numbering for all customers. Use `PARTITION BY CustomerID`.
2. Keep the rows where `RowNo = 1`.
3. Save the result in a temporary table named `#LatestOrder` with the columns `CustomerID`, `OrderID` and `OrderDate`.
4. Run `SELECT COUNT(*) FROM #LatestOrder;`. You must see 2000.

### Step 3: Three ways to rank when values tie
Two rows can have the same value. Then the three ranking functions give different numbers. Study this table.

| Name | Score | ROW_NUMBER | RANK | DENSE_RANK |
|---|---|---|---|---|
| Ann | 90 | 1 | 1 | 1 |
| Raj | 90 | 2 | 1 | 1 |
| Eve | 80 | 3 | 3 | 2 |

`ROW_NUMBER` never repeats. `RANK` repeats and then skips numbers. `DENSE_RANK` repeats and does not skip.
In `#Orders`, every `Amount` value appears in exactly two orders.

1. Rank the orders by `Amount`, highest first. Use `DENSE_RANK() OVER (ORDER BY Amount DESC)`. Name it `RankNo`.
2. Keep the rows where `RankNo <= 3`.
3. Save the result in a temporary table named `#TopThree` with the columns `OrderID`, `Amount` and `RankNo`.
4. Run `SELECT * FROM #TopThree ORDER BY RankNo, OrderID;`. You must see 6 rows. The highest Amount is 504.99.

### Step 4: Your problem, from a blank space
This step has no instructions for the code. It is normal to feel stuck. Use the card.

New idea: with a CTE, `INTO #Answer` goes in the last `SELECT`, before `FROM`. Study this shape.

```sql
DROP TABLE IF EXISTS #Tiny;
WITH Big AS (
    SELECT Name, Score FROM (VALUES ('Ann', 70), ('Raj', 90)) AS t(Name, Score)
)
SELECT Name
INTO #Tiny
FROM Big
WHERE Score > 80;
SELECT * FROM #Tiny;
```

You must see 1 row: Raj.

**The request:** The onboarding team wants the first order of every UK customer. For the same date, the smaller OrderID is first.

Save the result in `#Answer` with the columns `CustomerID`, `OrderID`, `OrderDate`. Start with `DROP TABLE IF EXISTS #Answer;`.
You must see 400 rows in `SELECT COUNT(*) FROM #Answer;`.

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

1. Why does `RANK() <= 3` give 4 rows here, but `DENSE_RANK() <= 3` gives 6 rows?
2. Why must you filter on `RowNo` in a second step?

## Check
Type `python go.py check` in the black window. The checker runs your file on a test copy of the data.
This checker is for practice only. It uses DuckDB, not SQL Server. It can accept code that SQL Server rejects.

The lesson passes only when `selftest.sql` shows `LESSON PASSED` on SQL Server.

1. Open a NEW query window in SSMS. Open `selftest.sql` in it.
2. In `work.sql`, copy everything under the line `-- YOUR CODE STARTS HERE`.
3. Paste it between the lines `-- PASTE START` and `-- PASTE END`.
4. Press F5. Look at the LAST two grids.

`FAIL` or `NOT RUN` tells you what to fix. A red error message is also useful. Read its first line.
