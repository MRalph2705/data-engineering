# 023 [WORK] Correlated subquery or window function
Part: SQL
Where: WORK (SQL Server 2017, temporary tables only)
Time: 2 to 3 blocks of 33:33 (an estimate, not measured)

## Goal
Write one answer in two ways: a correlated subquery and a window function. Prove that both give the same rows. Learn why the first way can be slow, and measure it in SSMS.

## Look first
Open `work.sql` in SSMS. Select the SETUP block at the top and press F5. It builds `#Customers`, `#Orders` and `#Sample`.
`#Sample` holds the orders of the customers 1 to 100. This is a small table, so the slow query finishes fast.
Highlight each query below, one at a time, and press F5.

```sql
SELECT COUNT(*) FROM #Sample;
SELECT COUNT(*) FROM #Sample WHERE CustomerID = 1;
```

You must see 5000 and then 50.

The task: for each order, find the average `Amount` of the EARLIER orders of the same customer. Earlier means a smaller `OrderDate`, or the same `OrderDate` and a smaller `OrderID`. The first order of a customer has no earlier order, so the answer is NULL. Round the average to 2 decimals.

## Build
You can stop after any step. Save with Ctrl and S, and continue in the next block.

Write all your code under the line `-- YOUR CODE STARTS HERE` in `work.sql`.

### Step 1: The correlated subquery
New idea: a correlated subquery is a `SELECT` inside a `SELECT` that uses a column of the outer row. Study this example.

```sql
SELECT t.Who, t.Score,
       (SELECT COUNT(*) FROM (VALUES ('Ann', 5), ('Ann', 8), ('Raj', 6)) AS s(Who, Score)
        WHERE s.Who = t.Who AND s.Score < t.Score) AS LowerScores
FROM (VALUES ('Ann', 5), ('Ann', 8), ('Raj', 6)) AS t(Who, Score);
```

You must see LowerScores of 0, 1 and 0. The inner query uses `t.Who` and `t.Score` from the outer row. So the inner query depends on the outer row.

1. Query `#Sample AS o`. Show `o.OrderID`.
2. Add a subquery in the `SELECT` list. Name the column `AvgBefore`.
3. In the subquery, read `#Sample AS p`. Keep the rows of the same customer that are earlier than `o`.
4. Return `ROUND(AVG(p.Amount), 2)`.
5. Save the result in `#AvgCorrelated`.
6. Run `SELECT COUNT(*), COUNT(AvgBefore) FROM #AvgCorrelated;`. You must see 5000 and 4900.
7. Look at customer 1 (the OrderID values 46000, 92000, 38000, 84000). You must see NULL, 25.00, 35.00 and 45.00.

SSMS can show 25.000000, 35.000000 and 45.000000. The `AVG` of a DECIMAL column gives 6 decimal places in SQL Server. The values are the same.

### Step 2: The same answer with a window function
New idea: a window frame can stop one row BEFORE the current row. `ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING` covers all earlier rows and not the current row.
For the first row of a partition, the frame is empty. The average of nothing is NULL.

1. Query `#Sample`. Show `OrderID`.
2. Add `AvgBefore`. Use `AVG(Amount) OVER (...)` with the frame above.
3. Use `PARTITION BY CustomerID` and `ORDER BY OrderDate, OrderID`.
4. Round the result to 2 decimals. Save it in `#AvgWindow`.
5. Run `SELECT COUNT(*), COUNT(AvgBefore) FROM #AvgWindow;`. You must see 5000 and 4900.

### Step 3: Prove that both ways agree
New idea: none. You used `EXCEPT` in lesson 021. `EXCEPT` treats two NULL values as equal, so it is right for this test.

1. Write `SELECT OrderID, AvgBefore FROM #AvgCorrelated EXCEPT SELECT OrderID, AvgBefore FROM #AvgWindow`.
2. Write the same query with the two tables swapped.
3. Count the rows of both queries. Add the two counts.
4. Save the one number in `#DiffCount`. Name the column `DiffRows`.
5. Run `SELECT * FROM #DiffCount;`. You must see 0.

### Step 4: Why the correlated way can be slow
Think about the work, not the SQL. The inner query depends on the outer row. So, in the simple plan, the engine runs the inner query again for each outer row.
Each run looks for the earlier orders of one customer. With no index, each run reads the whole table.
The window way reads the rows once, in order, and keeps a running average.

The file `counter.py` is a small model of this idea in Python. It counts the rows that each plan reads. It has three plans.

1. `correlated_scan`: the inner query reads the whole table for each outer row.
2. `correlated_indexed`: the inner query reads only the rows of the same customer.
3. `window`: one pass over the rows, in order.

Type `python lessons/023-correlated-vs-window/counter.py` in the black window. You must see this.

```
3 customers x 4 orders = 12 rows
  correlated, no index :          156 rows touched
  correlated, indexed  :           60 rows touched
  window, one pass     :           12 rows touched

100 customers x 50 orders = 5000 rows
  correlated, no index :   25,005,000 rows touched
  correlated, indexed  :      255,000 rows touched
  window, one pass     :        5,000 rows touched
```

The first count follows a rule: n rows for the outer loop, plus n times n rows for the inner runs. For 12 rows this is 12 + 144 = 156. The window plan reads each of the 12 rows once.
For the 5000 rows of `#Sample`, the simple plan reads about 5000 times more rows than the window plan.

This model has limits. It does not count the sort that the window plan needs. It does not copy the plans of SQL Server.

SQL Server can choose a better plan than the simple one. SQL Server rarely runs the nested-loop plan for this query. It often turns the subquery into a join and scans the table only a few times.

The window plan has its own cost. It adds a sort and reads of a worktable. So the window way does not always show fewer reads in SSMS.
The model shows why the correlated form has a risk. It does not tell you how many reads SQL Server makes. Step 5 does that.

### Step 5: Measure it in SSMS
New idea: `SET STATISTICS IO, TIME ON` makes SSMS print the work of each statement in the Messages tab. A logical read is one read of one 8 KB page of data from memory. Fewer logical reads usually means less work.
Stage 2 explains logical reads in more detail.

1. Open `selftest.sql` in SSMS.
2. Paste your correlated query between the two PASTE 1 lines. Paste your window query between the two PASTE 2 lines.
3. Select all and press F5.
4. Read the first grid. Each line says PASS, FAIL, NOT RUN or NOTE.
5. Read the second grid. Find `correlated_reads`, `window_reads`, `correlated_ms` and `window_ms`.
6. Paste the four numbers after the line `-- MEASURED` at the bottom of `work.sql`.

NOT RUN is not a fault. It means a result table does not exist or the counter did not move. Then read the logical reads in the Messages tab.

The numbers from the `STATISTICS IO` lines for `#Sample` in the Messages tab are the numbers to trust. The counter in the grid reads `sys.dm_exec_requests` in the middle of one batch, and it can lag.
This step is optional for the checker. The checker only tests that your numbers are more than 0. If the window way does not read fewer pages, the checker prints a note and does not fail. This is a real result on SQL Server 2017.

DuckDB timings are not SQL Server timings. The checker runs in DuckDB. DuckDB rewrites the correlated subquery into a join before it runs it. The DuckDB plan for the correlated query shows a hash join (DuckDB 2.0.1). So both ways are fast in DuckDB. Only SSMS shows the real cost in SQL Server.

### Step 6: Your problem, from a blank space
This step has no instructions for the code. It is normal to feel stuck. Use the card.

**The request:** For each order in #Sample, find the largest Amount of the EARLIER orders of the same customer. The first order gets NULL.

Save the result in `#Answer` with the columns `OrderID`, `MaxBefore`. Start with `DROP TABLE IF EXISTS #Answer;`.
You must see 5000 rows in `SELECT COUNT(*) FROM #Answer;`.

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
At the bottom of `work.sql`, write 2 to 4 sentences after `-- EXPLAIN:` in your own words. Answer these two questions. Write at least 40 words.

1. Why does the correlated subquery do more work than the window function in the simple plan?
2. Why does a faster time in DuckDB not prove anything about SQL Server?

## Check
Type `python go.py check` in the black window. The checker runs your file on a test copy of the data.
It also runs `counter.py` and tests its counts. If you pasted numbers after `-- MEASURED`, it tests that they make sense.

This checker is for practice only. It uses DuckDB, not SQL Server. It can accept code that SQL Server rejects.

The lesson passes only when `selftest.sql` shows `LESSON PASSED` on SQL Server.

1. Open a NEW query window in SSMS. Open `selftest.sql` in it.
2. Paste your Step 1 query in PASTE 1 and your Step 2 query in PASTE 2.
3. Paste your Step 6 code in PASTE 3. The notes at the top of the file explain the three places.
4. Press F5. Look at the LAST two grids.

`FAIL` or `NOT RUN` tells you what to fix. A red error message is also useful. Read its first line.
