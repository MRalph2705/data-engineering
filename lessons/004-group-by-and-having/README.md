# 004 [WORK] Group by and having: COUNT, SUM, AVG, MIN and MAX
Part: SQL basics
Where: WORK (SQL Server 2017, temporary tables only)
Time: 2 to 3 blocks of 33:33 (an estimate, not measured)

## Goal
Turn many rows into a few summary rows. Count, add and average the rows of each group. Keep only the groups that you want.

## Look first
An aggregate function reads many rows and returns one value. A group is a set of rows with the same value in one column. This lesson uses five aggregate functions.

| Function | Result |
|---|---|
| `COUNT(*)` | The number of rows |
| `SUM(x)` | The total of x |
| `AVG(x)` | The average of x |
| `MIN(x)` | The smallest x |
| `MAX(x)` | The biggest x |

Open `work.sql` in SSMS. Select the SETUP block at the top and press F5. It builds the temporary tables `#Customers` and `#Orders`.
Highlight the query below and press F5.

```sql
SELECT COUNT(*) FROM #Orders WHERE Status = 'shipped';
```

You must see 80000.

## Build
You can stop after any step. Save with Ctrl and S, and continue in the next block.

Write all your code under the line `-- YOUR CODE STARTS HERE` in `work.sql`. Keep the `-- Step N` lines. Write your query under each one.
The last `SELECT` under a step is the answer that the checker reads.

### Step 1: Summarize the whole table
New idea: an aggregate function without `GROUP BY` returns exactly one row. Study this small example.

```sql
SELECT COUNT(*) AS N, SUM(Score) AS Total, AVG(Score) AS Average, MIN(Score) AS Lowest, MAX(Score) AS Highest
FROM (VALUES ('Ann', 'Red', 70), ('Raj', 'Blue', 90), ('Eve', 'Red', 80), ('Tom', 'Blue', 60), ('Zoe', 'Red', 90)) AS t(Name, Team, Score);
```

You must see 1 row: N 5, Total 390, Average 78, Lowest 60 and Highest 90.

1. Write a query on `#Orders` that returns one row.
2. Show `COUNT(*)` as `Orders` and `SUM(Amount)` as `TotalAmount`.
3. Also show `AVG(Amount)` as `AvgAmount`, `MIN(Amount)` as `MinAmount` and `MAX(Amount)` as `MaxAmount`.
4. Run it. You must see 100000, 25499500, 254.995, 5 and 504.99.

SSMS can show extra zeros, for example 254.995000. The value is the same.

### Step 2: One row for each group with GROUP BY
New idea: `GROUP BY Team` makes one group for each different Team. The aggregate functions then work inside each group.

```sql
SELECT Team, COUNT(*) AS N, SUM(Score) AS Total
FROM (VALUES ('Ann', 'Red', 70), ('Raj', 'Blue', 90), ('Eve', 'Red', 80), ('Tom', 'Blue', 60), ('Zoe', 'Red', 90)) AS t(Name, Team, Score)
GROUP BY Team;
```

You must see 2 rows: Red with N 3 and Total 240, and Blue with N 2 and Total 150.
The rule: every column in the `SELECT` list must be in `GROUP BY` or inside an aggregate function.

1. Write a query on `#Orders`. Show `Status`, `COUNT(*)` as `Orders` and `SUM(Amount)` as `TotalAmount`.
2. Add `GROUP BY Status`.
3. Run it. You must see 3 rows. The shipped row has Orders 80000 and TotalAmount 20399800.

If you add `Name` to the small example and keep `GROUP BY Team`, you see error 8120. The message is `Column 't.Name' is invalid in the select list because it is not contained in either an aggregate function or the GROUP BY clause.`
In plain words: a group has many names, and SQL Server does not know which one to show. Add the column to `GROUP BY`, or put an aggregate function around it.

### Step 3: Group by two columns
New idea: `GROUP BY` can have more than one column. You get one row for each different pair of values.
`YEAR(OrderDate)` returns the year of a date as a number, for example 2025. You can use it in `GROUP BY`.

```sql
SELECT Team, Level, COUNT(*) AS N
FROM (VALUES ('Ann', 'Red', 'A'), ('Raj', 'Blue', 'A'), ('Eve', 'Red', 'A'), ('Tom', 'Blue', 'B'), ('Zoe', 'Red', 'B')) AS t(Name, Team, Level)
GROUP BY Team, Level;
```

You must see 4 rows: Red A has N 2. Red B, Blue A and Blue B have N 1. One column alone does not give these groups.

1. Write a query on `#Orders`. Show `CustomerID`, `YEAR(OrderDate)` as `OrderYear` and `COUNT(*)` as `Orders`.
2. Keep only the rows where `CustomerID IN (1, 2, 3)`.
3. Add `GROUP BY CustomerID, YEAR(OrderDate)`.
4. Run it. You must see 6 rows: the years 2024 and 2025 for each of the 3 customers. Each row has Orders 25.

Each customer has 50 orders in two years. If you group by `CustomerID` alone, you see 3 rows with Orders 50.

### Step 4: Filter groups with HAVING
New idea: `WHERE` removes rows before the groups are made. `HAVING` removes whole groups after the groups are made. Only `HAVING` can use an aggregate function.

```sql
SELECT Team, COUNT(*) AS N FROM (VALUES ('Ann', 'Red', 70), ('Raj', 'Blue', 90), ('Eve', 'Red', 80), ('Tom', 'Blue', 60), ('Zoe', 'Red', 90)) AS t(Name, Team, Score) WHERE Score >= 80 GROUP BY Team;
SELECT Team, COUNT(*) AS N FROM (VALUES ('Ann', 'Red', 70), ('Raj', 'Blue', 90), ('Eve', 'Red', 80), ('Tom', 'Blue', 60), ('Zoe', 'Red', 90)) AS t(Name, Team, Score) GROUP BY Team HAVING COUNT(*) > 2;
```

You must see Blue 1 and Red 2 for the first query. You must see Red 3 for the second query.

1. Write a query on `#Orders`. Show `CustomerID` and `SUM(Amount)` as `TotalAmount`.
2. Use `WHERE` to keep only the orders with the Status `'shipped'`.
3. Add `GROUP BY CustomerID`. Then add `HAVING SUM(Amount) > 13000`.
4. Run it. You must see 400 rows.

If you write `WHERE SUM(Amount) > 13000`, you see error 147. The message is `An aggregate may not appear in the WHERE clause unless it is in a subquery contained in a HAVING clause or a select list, and the column being aggregated is an outer reference.` Move the test to `HAVING`.

### Step 5: Count different values with COUNT(DISTINCT)
New idea: `COUNT(DISTINCT x)` counts each different value once. The clauses run in this order: `FROM`, `WHERE`, `GROUP BY`, `HAVING`, `SELECT`, `ORDER BY`.

```sql
SELECT COUNT(*) AS N, COUNT(DISTINCT Score) AS DistinctScores
FROM (VALUES ('Ann', 'Red', 70), ('Raj', 'Blue', 90), ('Eve', 'Red', 80), ('Tom', 'Blue', 60), ('Zoe', 'Red', 90)) AS t(Name, Team, Score);
```

You must see N 5 and DistinctScores 4. The score 90 appears twice.

1. Write a query on `#Orders`. Keep only the orders with `Amount > 500`.
2. Show `Status`, `COUNT(*)` as `Orders` and `COUNT(DISTINCT CustomerID)` as `Customers`.
3. Add `GROUP BY Status`.
4. Run it. You must see 3 rows. The shipped row has Orders 800 and Customers 400.

### Step 6: Your problem, from a blank space
This step has no instructions for the code. It is normal to feel stuck. Use the card.

**The request:** The sales lead wants the customers who spent more than 13200 in total. Show how many orders each one has and the total. Count every order, with any status.

Save the result in `#Answer` with the columns `CustomerID`, `Orders`, `TotalAmount`. Start with `DROP TABLE IF EXISTS #Answer;`.
You must see 99 rows in `SELECT COUNT(*) FROM #Answer;`.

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

1. Why can `HAVING` use `SUM` but `WHERE` cannot?
2. What does error 8120 tell you, and how do you fix it?

## Check
Type `python go.py check` in the black window. The checker runs your file on a test copy of the data.
This checker is for practice only. It uses DuckDB, not SQL Server. It can accept code that SQL Server rejects.

The lesson passes only when `selftest.sql` shows `LESSON PASSED` on SQL Server.

1. Open a NEW query window in SSMS. Open `selftest.sql` in it.
2. In `work.sql`, copy everything under the line `-- YOUR CODE STARTS HERE`.
3. Paste it between the lines `-- PASTE START` and `-- PASTE END`.
4. Press F5. Look at the LAST two grids.

`FAIL` or `NOT RUN` tells you what to fix. A red error message is also useful. Read its first line.
