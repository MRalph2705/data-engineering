# 019 [WORK] Running totals and moving sums
Part: SQL
Where: WORK (SQL Server 2017, temporary tables only)
Time: 2 to 3 blocks of 33:33 (an estimate, not measured)

## Goal
Add up values row by row with `SUM() OVER`. Learn what a window frame is, why tied dates give equal totals by default, and how to build a 7-day moving sum.

## Look first
Open `work.sql` in SSMS. Select the SETUP block at the top and press F5. It builds `#Customers` and `#Orders`.
Highlight each query below, one at a time, and press F5.

```sql
SELECT COUNT(DISTINCT OrderDate) AS Days, MIN(OrderDate) AS FirstDay, MAX(OrderDate) AS LastDay FROM #Orders;
SELECT COUNT(*) FROM #Orders WHERE OrderDate = '2024-01-01';
```

You must see 730 days, from 2024-01-01 to 2025-12-30. Then you must see 136 orders on 2024-01-01.

## Build
You can stop after any step. Save with Ctrl and S, and continue in the next block.

Write all your code under the line `-- YOUR CODE STARTS HERE` in `work.sql`.

### Step 1: One row for each day
New idea: first make the table that has one row for each `OrderDate`. A running total needs one row for each step.

1. Write a query on `#Orders` that groups by `OrderDate`.
2. Show `OrderDate`, `COUNT(*)` as `Orders` and `SUM(Amount)` as `Sales`.
3. Save the result in a temporary table named `#DailySales`. Use `SELECT ... INTO`.
4. Run `SELECT COUNT(*) FROM #DailySales;`. You must see 730.
5. Look at the first row. You must see 136 orders and Sales of 34931.60.

### Step 2: A running total
New idea: `SUM(...) OVER (ORDER BY ...)` adds the current row to all rows before it. Study this small example.

```sql
SELECT DayNo, Sales, SUM(Sales) OVER (ORDER BY DayNo ROWS UNBOUNDED PRECEDING) AS Running
FROM (VALUES (1, 10), (2, 20), (3, 5)) AS t(DayNo, Sales);
```

You must see Running values of 10, 30 and 35.

`ROWS UNBOUNDED PRECEDING` means: start at the first row and stop at the current row. It is the short form of `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.

1. Query `#DailySales`. Show `OrderDate`, `Sales` and a column `RunningSales`.
2. Make `RunningSales` the sum of `Sales` ordered by `OrderDate`. Use `ROWS UNBOUNDED PRECEDING`.
3. Save the result in `#RunningSales`.
4. Look at the rows. The second row must show 69918.89.
5. Look at the last row. You must see 25499500.00. This is the sum of every order.

### Step 3: What a frame is, and what happens with ties
New idea: a frame is the set of rows that the function adds up for the current row. `ROWS` counts rows. `RANGE` counts values.
If you write `ORDER BY` and no frame, SQL Server uses `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. This is in the Microsoft page for the OVER clause.

`RANGE` includes every row that has the same `ORDER BY` value as the current row. Study this example with a tied date.

```sql
SELECT Name, SaleDate, Amount,
       SUM(Amount) OVER (ORDER BY SaleDate) AS DefaultFrame,
       SUM(Amount) OVER (ORDER BY SaleDate, Name ROWS UNBOUNDED PRECEDING) AS RowsFrame
FROM (VALUES ('A', '2025-01-01', 10), ('B', '2025-01-01', 20), ('C', '2025-01-02', 5)) AS t(Name, SaleDate, Amount);
```

You must see DefaultFrame values of 30, 30 and 35. You must see RowsFrame values of 10, 30 and 35.
Rows A and B share a date. The default frame gives both rows the total of both. The `ROWS` frame adds one row at a time.

Add `Name` to the `ORDER BY` of the `ROWS` version. Then the order of tied rows has one answer.

1. Query `#Orders` for the rows with `OrderDate <= '2024-01-03'`. Show `OrderID`, `OrderDate` and `Amount`.
2. Add `RunDefault`. Use `SUM(Amount) OVER (ORDER BY OrderDate)`.
3. Add `RunRows`. Use `ORDER BY OrderDate, OrderID` and `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.
4. Save the result in `#TieDemo`.
5. Run `SELECT COUNT(*), COUNT(DISTINCT RunDefault), COUNT(DISTINCT RunRows) FROM #TieDemo;`. You must see 410, 3 and 410.
6. Find OrderID 730. It is the first row of 2024-01-01. You must see RunDefault 34931.60 and RunRows 275.10.

### Step 4: A 7-day moving sum
New idea: a frame can start a fixed number of rows back. `ROWS BETWEEN 6 PRECEDING AND CURRENT ROW` takes the current row and the 6 rows before it. That is 7 rows.
SQL Server does not allow `RANGE` with a number such as `6 PRECEDING`. You must use `ROWS`.
Study this small example with 2 rows back.

```sql
SELECT DayNo, Sales, SUM(Sales) OVER (ORDER BY DayNo ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS Moving3
FROM (VALUES (1, 10), (2, 20), (3, 5), (4, 40)) AS t(DayNo, Sales);
```

You must see Moving3 values of 10, 30, 35 and 65. The first rows have fewer rows in the frame.

1. Query `#DailySales`. Show `OrderDate` and `Sales`.
2. Add `DaysInWindow`. Use `COUNT(*)` with the 7-row frame.
3. Add `Moving7`. Use `SUM(Sales)` with the same frame.
4. Save the result in `#Moving7`.
5. Look at the first row. You must see DaysInWindow 1 and Moving7 34931.60.
6. Look at 2024-01-07. You must see DaysInWindow 7 and Moving7 244115.69. Then 2024-01-08 must show 243975.52.
7. Look at the last row. You must see Moving7 243112.24.

`ROWS` counts rows, not days. This works here because `#DailySales` has exactly one row for each day and the table has every day. If a day has no row, the frame reaches back one extra day for each missing day.

### Step 5: Your problem, from a blank space
This step has no instructions for the code. It is normal to feel stuck. Use the card.

**The request:** The finance team wants the sales of each month of 2024 and the running total for the year.

Save the result in `#Answer` with the columns `MonthStart`, `Sales`, `RunningSales`. Start with `DROP TABLE IF EXISTS #Answer;`.
You must see 12 rows in `SELECT COUNT(*) FROM #Answer;`.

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
At the bottom of `work.sql`, write 3 to 6 sentences after `-- EXPLAIN:` in your own words. Answer these three questions. Write at least 40 words.

1. Why do all orders of one date show the same `RunDefault`?
2. Why must you add `OrderID` to the `ORDER BY` of the `ROWS` version?
3. Why does the 7-day sum use `6 PRECEDING` and not `7 PRECEDING`?

## Check
Type `python go.py check` in the black window. The checker runs your file on a test copy of the data.
This checker is for practice only. It uses DuckDB, not SQL Server. It can accept code that SQL Server rejects.

The lesson passes only when `selftest.sql` shows `LESSON PASSED` on SQL Server.

1. Open a NEW query window in SSMS. Open `selftest.sql` in it.
2. In `work.sql`, copy everything under the line `-- YOUR CODE STARTS HERE`.
3. Paste it between the lines `-- PASTE START` and `-- PASTE END`.
4. Press F5. Look at the LAST two grids.

`FAIL` or `NOT RUN` tells you what to fix. A red error message is also useful. Read its first line.
