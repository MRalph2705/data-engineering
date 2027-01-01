# 020 [WORK] LAG and LEAD: compare a row with its neighbour
Part: SQL
Where: WORK (SQL Server 2017, temporary tables only)
Time: 2 to 3 blocks of 33:33 (an estimate, not measured)

## Goal
Read the value of the row before or after the current row. Use it to find the change from the last month, and the days between the orders of one customer.

## Look first
Open `work.sql` in SSMS. Select the SETUP block at the top and press F5. It builds `#Customers` and `#Orders`.
Highlight the query below and press F5.

```sql
SELECT OrderID, OrderDate FROM #Orders WHERE CustomerID = 1 ORDER BY OrderDate, OrderID;
```

You must see 50 rows. The first three rows are OrderID 46000 on 2024-01-11, OrderID 92000 on 2024-01-21 and OrderID 38000 on 2024-02-10.

## Build
You can stop after any step. Save with Ctrl and S, and continue in the next block.

Write all your code under the line `-- YOUR CODE STARTS HERE` in `work.sql`.

### Step 1: Sales for each month
New idea: none. This step builds the table for Step 2. `YEAR(date)` gives the year as a number. `MONTH(date)` gives the month as a number from 1 to 12.
Use `DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)` to get the first day of a month.

1. Query `#Orders`. Group by the first day of the month. Name it `MonthStart`.
2. Show `MonthStart`, `COUNT(*)` as `Orders` and `SUM(Amount)` as `Sales`.
3. Save the result in `#MonthlySales`.
4. Run `SELECT * FROM #MonthlySales ORDER BY MonthStart;`. You must see 24 rows.
5. The first row must show 4246 orders and Sales of 1081600.45.
6. The last row is 2025-12-01. It must show 4101 orders and Sales of 1044576.50. The month is short by one day, so the Sales are lower.

### Step 2: LAG gives the value of the previous row
New idea: `LAG(Sales) OVER (ORDER BY MonthStart)` gives the `Sales` of the row before. The first row has no row before it, so it gets NULL. Study this example.

```sql
SELECT MonthNo, Sales, LAG(Sales) OVER (ORDER BY MonthNo) AS PrevSales,
       Sales - LAG(Sales) OVER (ORDER BY MonthNo) AS Change
FROM (VALUES (1, 100), (2, 130), (3, 120)) AS t(MonthNo, Sales);
```

You must see NULL and NULL in the first row. Then you must see 100 and 30. Then 130 and -10.

1. Query `#MonthlySales`. Show `MonthStart` and `Sales`.
2. Add `PrevSales`. Use `LAG(Sales)` ordered by `MonthStart`.
3. Add `Change`. It is `Sales` minus `PrevSales`.
4. Save the result in `#MonthlyChange`.
5. Run `SELECT * FROM #MonthlyChange ORDER BY MonthStart;`. The first row must have NULL in `PrevSales` and `Change`.
6. The row of 2024-02-01 must show Change of -68288.60. The row of 2024-03-01 must show 71077.00.

You can write `LAG(Sales, 1, 0)`. The third value replaces the NULL. Use it with care. A zero is not the same as "no data".

### Step 3: LEAD, and a step of more than one row
New idea: `LEAD` is the same as `LAG`, but it looks forward. The second value is the offset, the number of rows to jump. Study this example.

```sql
SELECT MonthNo, Sales, LEAD(Sales) OVER (ORDER BY MonthNo) AS NextSales,
       LAG(Sales, 2) OVER (ORDER BY MonthNo) AS TwoBack
FROM (VALUES (1, 100), (2, 130), (3, 120), (4, 90)) AS t(MonthNo, Sales);
```

You must see NextSales of 130, 120, 90 and NULL. You must see TwoBack of NULL, NULL, 100 and 130.

1. Query `#MonthlySales`. Show `MonthStart` and `Sales`.
2. Add `NextSales`. Use `LEAD(Sales)` ordered by `MonthStart`.
3. Add `SalesLastYear`. Use `LAG(Sales, 12)`. Twelve rows back is the same month one year before.
4. Save the result in `#MonthlyAround`.
5. The first row must show NextSales of 1013311.85. The last row must show NULL in `NextSales`.
6. Count the NULL values in `SalesLastYear`. You must see 12.
7. The row of 2025-01-01 must show SalesLastYear of 1081600.45.

### Step 4: PARTITION BY and the days between orders
New idea: `PARTITION BY` restarts `LAG` for each group. Study this example.

```sql
SELECT Who, DayNo, LAG(DayNo) OVER (PARTITION BY Who ORDER BY DayNo) AS PrevDay
FROM (VALUES ('Ann', 1), ('Ann', 4), ('Raj', 2), ('Raj', 3)) AS t(Who, DayNo);
```

You must see PrevDay of NULL, 1, NULL and 2. Each person starts with NULL.

1. Query `#Orders`. Show `CustomerID`, `OrderID` and `OrderDate`.
2. Add `PrevOrderDate`. Use `LAG(OrderDate)` with `PARTITION BY CustomerID`. Order by `OrderDate, OrderID`.
3. Add `DaysSincePrev`. Use `DATEDIFF(DAY, PrevOrderDate, OrderDate)`.
4. Save the result in `#OrderGaps`. You can use a CTE for the `LAG`, then compute `DATEDIFF` in the next step.
5. Run `SELECT COUNT(*), COUNT(PrevOrderDate) FROM #OrderGaps;`. You must see 100000 and 98000. Each of the 2000 customers has one NULL.
6. Look at customer 1. The second order (OrderID 92000) must show DaysSincePrev of 10. The third (OrderID 38000) must show 20.
7. Run `SELECT DaysSincePrev, COUNT(*) FROM #OrderGaps GROUP BY DaysSincePrev;`. You must see 10 for 53270 rows, 20 for 44730 rows and NULL for 2000 rows.

### Step 5: See the mistake
New idea: none. Remove `PARTITION BY` and see what happens. The query runs without an error, but the answer is wrong.

1. Query `#Orders`. Add `PrevCustomerID`. Use `LAG(CustomerID)` ordered by `OrderDate, OrderID`. Do not partition.
2. In the next step, count the rows where `PrevCustomerID` is not the same as `CustomerID`.
3. Save the one number in `#CrossCustomer`. Name the column `CrossRows`.
4. Run `SELECT * FROM #CrossCustomer;`. You must see 99999.

Every row except the first has a previous row of another customer. A `LAG` without `PARTITION BY` mixes the customers.

### Step 6: Your problem, from a blank space
This step has no instructions for the code. It is normal to feel stuck. Use the card.

**The request:** The manager asks: in which months did sales fall from the month before? Show the month, its sales and the change.

Save the result in `#Answer` with the columns `MonthStart`, `Sales`, `Change`. Start with `DROP TABLE IF EXISTS #Answer;`.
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
At the bottom of `work.sql`, write 3 to 6 sentences after `-- EXPLAIN:` in your own words. Answer these two questions. Write at least 40 words.

1. Why is the first row of a `LAG` NULL, and what happens to `Change` in that row?
2. Why does the number 99999 in Step 5 mean that the query without `PARTITION BY` is wrong?

## Check
Type `python go.py check` in the black window. The checker runs your file on a test copy of the data.
This checker is for practice only. It uses DuckDB, not SQL Server. It can accept code that SQL Server rejects.

The lesson passes only when `selftest.sql` shows `LESSON PASSED` on SQL Server.

1. Open a NEW query window in SSMS. Open `selftest.sql` in it.
2. In `work.sql`, copy everything under the line `-- YOUR CODE STARTS HERE`.
3. Paste it between the lines `-- PASTE START` and `-- PASTE END`.
4. Press F5. Look at the LAST two grids.

`FAIL` or `NOT RUN` tells you what to fix. A red error message is also useful. Read its first line.
