# 006 [WORK] Subqueries and CTEs: a query inside a query
Part: SQL basics
Where: WORK (SQL Server 2017, temporary tables only)
Time: 2 to 3 blocks of 33:33 (an estimate, not measured)

## Goal
Use the result of one query inside another query. Split a long query into named steps.

## Look first
A subquery is a query inside brackets, inside another query. Think of the inner query as running first. Then the outer query uses the result.
A correlated subquery is the one exception. Step 5 teaches it.

A subquery can give one value, a list of values or a small table. Each kind goes in a different place.
This lesson uses `#Orders` and `#Shipments`. Run the SETUP block and the query below.

```sql
SELECT AVG(Amount) FROM #Orders;
```

You must see 254.995. SSMS can show extra zeros after it.

## Build
You can stop after any step. Save with Ctrl and S, and continue in the next block.

Write all your code under the line `-- YOUR CODE STARTS HERE` in `work.sql`. Keep the `-- Step N` lines. Write your query under each one.
The last `SELECT` under a step is the answer that the checker reads.

### Step 1: A subquery that gives one value
New idea: put a query that returns one value inside brackets. Use it like a number. Study this small example.

```sql
SELECT Name FROM (VALUES ('Ann', 70), ('Raj', 90), ('Eve', 80), ('Tom', 60), ('Zoe', 90)) AS t(Name, Score)
WHERE Score > (SELECT AVG(Score) FROM (VALUES ('Ann', 70), ('Raj', 90), ('Eve', 80), ('Tom', 60), ('Zoe', 90)) AS u(Name, Score));
```

You must see Raj, Eve and Zoe. The average is 78.

1. Write a query on `#Orders` that returns one value: `COUNT(*)` with the name `AboveAverage`.
2. Add a `WHERE` that keeps the orders with `Amount` bigger than `(SELECT AVG(Amount) FROM #Orders)`.
3. Run it. You must see 50000.

More than one row from the inner query gives error 512: `Subquery returned more than 1 value. This is not permitted when the subquery follows =, !=, <, <= , >, >= or when the subquery is used as an expression.` Use an aggregate function so that the inner query returns one row.

### Step 2: A subquery that gives a list
New idea: `IN (SELECT ...)` tests if a value is in a list that a query makes. Each match counts once. A join can repeat a row, but `IN` does not.

Use these two small tables. `c` holds customers. `o` holds orders.

```sql
SELECT Name
FROM (VALUES (1, 'Ann'), (2, 'Raj'), (3, 'Eve')) AS c(CustomerID, Name)
WHERE CustomerID IN (SELECT CustomerID FROM (VALUES (10, 1, 50), (11, 1, 20), (12, 2, 30), (13, 4, 20)) AS o(OrderID, CustomerID, Amount));
```

You must see Ann and Raj. Ann has two orders but you see her once.

1. Write a query on `#Customers`. Show `CustomerID` and `Country`.
2. Keep the customers where `CustomerID IN` a subquery. The subquery gets `CustomerID` from `#Orders` where `Amount > 504.9`.
3. Add `ORDER BY CustomerID` at the end, because SQL Server does not promise a row order.
4. Run it. You must see 9 rows. The first CustomerID is 66.

### Step 3: The NOT IN trap with NULL
New idea: `NOT IN` gives no rows if the list contains one NULL. The test with NULL is unknown, so no row passes.

In this example, order 13 has a NULL CustomerID.

```sql
SELECT Name FROM (VALUES (1, 'Ann'), (2, 'Raj'), (3, 'Eve')) AS c(CustomerID, Name)
WHERE CustomerID NOT IN (SELECT CustomerID FROM (VALUES (10, 1, 50), (11, 1, 20), (12, 2, 30), (13, NULL, 20)) AS o(OrderID, CustomerID, Amount));
```

You must see 0 rows. Without the NULL, you must see Eve.

1. Write a query on `#Customers` that returns `COUNT(*)` with the name `NoBigOrder`.
2. Add a `WHERE` with `CustomerID NOT IN` a subquery. The subquery gets `CustomerID` from `#Orders` where `Amount > 504.9`.
3. Run it. You must see 1991.
4. Inside the brackets, add `UNION ALL SELECT NULL` after the subquery. Run it. You must see 0.
5. Remove the `UNION ALL SELECT NULL` again. Keep the query that gives 1991.

### Step 4: EXISTS and NOT EXISTS
New idea: `EXISTS (SELECT 1 ...)` is true when the inner query returns at least one row. `NOT EXISTS` is true when it returns no row. It does not have the NULL trap of `NOT IN`.

```sql
SELECT Name FROM (VALUES (1, 'Ann'), (2, 'Raj'), (3, 'Eve')) AS c(CustomerID, Name)
WHERE NOT EXISTS (SELECT 1 FROM (VALUES (10, 1, 50), (11, 1, 20), (12, 2, 30), (13, NULL, 20)) AS o(OrderID, CustomerID, Amount) WHERE o.CustomerID = c.CustomerID);
```

You must see Eve. The NULL does not stop the test.

1. Write a query on `#Orders AS o` that returns `COUNT(*)` with the name `NoParcel`.
2. Add `WHERE NOT EXISTS (SELECT 1 FROM #Shipments AS s WHERE s.OrderID = o.OrderID)`.
3. Run it. You must see 20000. This is the same number as the LEFT JOIN in 005.

### Step 5: A correlated subquery
New idea: a correlated subquery uses a column of the outer query. Think of it as running once for each outer row. The `EXISTS` test in Step 4 is also correlated.

```sql
SELECT Name FROM (VALUES ('Ann', 'Red', 70), ('Raj', 'Blue', 90), ('Eve', 'Red', 80), ('Tom', 'Blue', 60), ('Zoe', 'Red', 90)) AS p(Name, Team, Score)
WHERE Score > (SELECT AVG(Score) FROM (VALUES ('Ann', 'Red', 70), ('Raj', 'Blue', 90), ('Eve', 'Red', 80), ('Tom', 'Blue', 60), ('Zoe', 'Red', 90)) AS q(Name, Team, Score) WHERE q.Team = p.Team);
```

You must see Raj and Zoe. The Red average is 80 and the Blue average is 75.

1. Write a query on `#Orders AS o` that returns `COUNT(*)` with the name `AboveOwnAverage`.
2. Add a `WHERE` that keeps the orders with `Amount` bigger than a subquery.
3. The subquery is `SELECT AVG(Amount) FROM #Orders AS i WHERE i.CustomerID = o.CustomerID`.
4. Run it. You must see 48000.

### Step 6: A subquery in FROM
New idea: a subquery in `FROM` is a derived table. It is a small table that exists only for this query. It needs an alias. Every column in it needs a name.

```sql
SELECT AVG(t.Total) AS AvgTotal
FROM (SELECT CustomerID, SUM(Amount) AS Total
      FROM (VALUES (10, 1, 50), (11, 1, 20), (12, 2, 30), (13, 4, 20)) AS o(OrderID, CustomerID, Amount)
      GROUP BY CustomerID) AS t;
```

You must see 40. The totals are 70, 30 and 20.

1. Write the inner query on `#Orders`. Show `CustomerID` and `SUM(Amount)` with the name `Total`. Group by `CustomerID`.
2. Put the inner query in brackets after `FROM`. Give it the alias `t`.
3. In the outer query, show `AVG(t.Total)` with the name `AvgCustomerTotal`.
4. Run it. You must see 12749.75.

A missing alias gives error 102. The message starts with `Incorrect syntax near` and names the closing bracket or the semicolon that follows the subquery. A column with no name gives error 8155: `No column name was specified for column 2 of 't'.` Add `AS` and a name.

### Step 7: Name each step with a CTE
New idea: a CTE (common table expression) gives a name to a query. You write it with `WITH name AS (...)` before the main query. You can write more than one, with a comma between them.

```sql
WITH Totals AS (
    SELECT CustomerID, SUM(Amount) AS Total
    FROM (VALUES (10, 1, 50), (11, 1, 20), (12, 2, 30), (13, 4, 20)) AS o(OrderID, CustomerID, Amount)
    GROUP BY CustomerID
),
Av AS (SELECT AVG(Total) AS AvgTotal FROM Totals)
SELECT t.CustomerID, t.Total
FROM Totals AS t CROSS JOIN Av AS a
WHERE t.Total > a.AvgTotal;
```

You must see 1 row: CustomerID 1 with Total 70.

1. Write a CTE named `CustomerTotal`. It shows `CustomerID` and `SUM(Amount)` as `Total` from `#Orders`, grouped by `CustomerID`.
2. Write a second CTE named `AverageTotal`. It shows `AVG(Total)` as `AvgTotal` from `CustomerTotal`.
3. In the main query, show `COUNT(*)` as `AboveAverageCustomers`. Join the two CTEs with `CROSS JOIN`.
4. Keep the rows where `Total > AvgTotal`. Run it. You must see 1000.

If the line before `WITH` has no semicolon, you see error 319 or error 336. Error 319 says `Incorrect syntax near the keyword 'with'`. When the line before ends with a name or an alias, SQL Server often gives error 336 instead. It says `Incorrect syntax near` and that name.

Both messages also say that the previous statement must end with a semicolon. The exact words can differ. End every statement with a semicolon.

### Step 8: Your problem, from a blank space
This step has no instructions for the code. It is normal to feel stuck. Use the card.

**The request:** Marketing wants the UK customers whose total is over the average total of all customers.

Save the result in `#Answer` with the columns `CustomerID`, `Total`. Start with `DROP TABLE IF EXISTS #Answer;`.
You must see 200 rows in `SELECT COUNT(*) FROM #Answer;`.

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

1. Why does `NOT IN` return no rows when the list has a NULL?
2. What is the difference between a derived table and a CTE?

## Check
Type `python go.py check` in the black window. The checker runs your file on a test copy of the data.
This checker is for practice only. It uses DuckDB, not SQL Server. It can accept code that SQL Server rejects.

The lesson passes only when `selftest.sql` shows `LESSON PASSED` on SQL Server.

1. Open a NEW query window in SSMS. Open `selftest.sql` in it.
2. In `work.sql`, copy everything under the line `-- YOUR CODE STARTS HERE`.
3. Paste it between the lines `-- PASTE START` and `-- PASTE END`.
4. Press F5. Look at the LAST two grids.

`FAIL` or `NOT RUN` tells you what to fix. A red error message is also useful. Read its first line.
