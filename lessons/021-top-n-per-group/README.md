# 021 [WORK] Top N per group: ROW_NUMBER or CROSS APPLY
Part: SQL
Where: WORK (SQL Server 2017, temporary tables only)
Time: 2 to 3 blocks of 33:33 (an estimate, not measured)

## Goal
Get the 3 largest orders of every customer in two ways: with `ROW_NUMBER` and with `CROSS APPLY (SELECT TOP 3 ...)`. See what happens when the Amounts tie.

## Look first
Open `work.sql` in SSMS. Select the SETUP block at the top and press F5. It builds `#Customers` and `#Orders`.
Highlight the query below and press F5.

```sql
SELECT TOP 6 OrderID, Amount FROM #Orders WHERE CustomerID = 1 ORDER BY Amount DESC, OrderID;
```

You must see OrderID 4000 and 54000 with Amount 485.00. Then 8000 and 58000 with 465.00. Then 12000 and 62000 with 445.00.
Each Amount of a customer appears in exactly 2 orders. Keep this in mind. It matters in Step 4.

## Build
You can stop after any step. Save with Ctrl and S, and continue in the next block.

Write all your code under the line `-- YOUR CODE STARTS HERE` in `work.sql`.
In Steps 1 and 2, break ties with `OrderID`. The smaller `OrderID` comes first.

### Step 1: ROW_NUMBER and a filter
New idea: number the rows of each customer with the largest Amount first. Keep the rows with a number of 3 or less.
You know this from lesson 018. The numbering must be in a CTE or in a subquery in `FROM`, because `WHERE` cannot use a window function.

1. Number the orders of each customer. Use `PARTITION BY CustomerID ORDER BY Amount DESC, OrderID`. Name it `RowNo`.
2. Keep the rows where `RowNo <= 3`.
3. Save `CustomerID`, `OrderID`, `Amount` and `RowNo` in `#TopRN`.
4. Run `SELECT COUNT(*) FROM #TopRN;`. You must see 6000.
5. Look at customer 1. You must see OrderID 4000, 54000 and 8000 with RowNo 1, 2 and 3.

### Step 2: CROSS APPLY
New idea: `CROSS APPLY` runs a small query once for each row of the left table. The small query can use the columns of that row. Study this example.

```sql
SELECT g.Grp, t.Score
FROM (VALUES ('A'), ('B')) AS g(Grp)
CROSS APPLY (SELECT TOP 2 s.Score
             FROM (VALUES ('A', 5), ('A', 9), ('A', 7), ('B', 4), ('B', 8)) AS s(Grp, Score)
             WHERE s.Grp = g.Grp
             ORDER BY s.Score DESC) AS t;
```

You must see group A with 9 and 7. You must see group B with 8 and 4.

`TOP` needs an `ORDER BY`. Without it, SQL Server returns rows in an undefined order. The Microsoft page for `TOP` says to always use `ORDER BY` with `TOP`.

1. Start from `#Customers AS c`. This table has one row for each customer.
2. Add `CROSS APPLY` with a `SELECT TOP 3` on `#Orders`. Match `o.CustomerID = c.CustomerID`.
3. Order the small query by `Amount DESC, OrderID`.
4. Save `CustomerID`, `OrderID` and `Amount` in `#TopApply`.
5. Run `SELECT COUNT(*) FROM #TopApply;`. You must see 6000.

`CROSS APPLY` drops a customer who has no orders. `OUTER APPLY` keeps that customer with NULL values. Here every customer has orders, so both give the same rows.

### Step 3: Prove that the two ways agree
New idea: `EXCEPT` returns the rows of the first query that are not in the second query. If both `EXCEPT` queries return nothing, the two tables hold the same rows.

1. Write `SELECT CustomerID, OrderID, Amount FROM #TopRN EXCEPT SELECT CustomerID, OrderID, Amount FROM #TopApply`.
2. Write the same query with the two tables swapped.
3. Count the rows of both queries and add the two counts.
4. Save the one number in `#SameCheck`. Name the column `DiffRows`.
5. Run `SELECT * FROM #SameCheck;`. You must see 0.

### Step 4: What ties do
New idea: tied values need a rule. `ROW_NUMBER` and `TOP 3` always give exactly 3 rows, so they must pick one of two tied rows. `RANK` keeps both.
Study this example. Ann has 90. Raj and Eve tie with 80.

```sql
SELECT Score, ROW_NUMBER() OVER (ORDER BY Score DESC) AS RowNo, RANK() OVER (ORDER BY Score DESC) AS RankNo
FROM (VALUES ('Ann', 90), ('Raj', 80), ('Eve', 80), ('Tom', 70)) AS t(Name, Score);
```

You must see RowNo of 1, 2, 3 and 4. You must see RankNo of 1, 2, 2 and 4.

For customer 1, the orders 8000 and 58000 both have Amount 465.00. They are the third and the fourth. `ROW_NUMBER` with `OrderID` as tie-breaker keeps 8000 and drops 58000. Without `OrderID` the choice is not defined.

1. Rank the orders of each customer. Use `RANK() OVER (PARTITION BY CustomerID ORDER BY Amount DESC)`. Name it `RankNo`.
2. Keep the rows where `RankNo <= 3`.
3. Save `CustomerID`, `OrderID`, `Amount` and `RankNo` in `#TopTies`.
4. Run `SELECT COUNT(*) FROM #TopTies;`. You must see 8000.
5. Look at customer 1. You must see RankNo of 1, 1, 3 and 3. Each customer has 4 rows, not 3.

Optional, in SSMS only. Change your `APPLY` query to `SELECT TOP (3) WITH TIES`.

Remove `OrderID` from its `ORDER BY`. Then `Amount` is the only sort key, and the ties show. The Microsoft page says `WITH TIES` returns the rows that tie for the last place. It needs `ORDER BY`. The checker does not run this form.

Count the rows. You expect 8000. If you see another number, tell your teacher.

### Step 5: Your problem, from a blank space
This step has no instructions for the code. It is normal to feel stuck. Use the card.

**The request:** Each country manager wants the 2 largest orders of their country. For the same Amount, the smaller OrderID is first.

Save the result in `#Answer` with the columns `Country`, `OrderID`, `Amount`. Start with `DROP TABLE IF EXISTS #Answer;`.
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
At the bottom of `work.sql`, write 3 to 6 sentences after `-- EXPLAIN:` in your own words. Answer these three questions. Write at least 40 words.

1. Why do `ROW_NUMBER` and `TOP 3` both give 6000 rows, and `RANK` gives 8000 rows?
2. Why must you add `OrderID` to the `ORDER BY` in Steps 1 and 2?
3. When do you choose `RANK`, and when do you choose `ROW_NUMBER`?

## Check
Type `python go.py check` in the black window. The checker runs your file on a test copy of the data.
This checker is for practice only. It uses DuckDB, not SQL Server. It can accept code that SQL Server rejects.

The lesson passes only when `selftest.sql` shows `LESSON PASSED` on SQL Server.

1. Open a NEW query window in SSMS. Open `selftest.sql` in it.
2. In `work.sql`, copy everything under the line `-- YOUR CODE STARTS HERE`.
3. Paste it between the lines `-- PASTE START` and `-- PASTE END`.
4. Press F5. Look at the LAST two grids.

`FAIL` or `NOT RUN` tells you what to fix. A red error message is also useful. Read its first line.
