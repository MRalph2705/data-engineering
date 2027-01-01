# 005 [WORK] Joins: INNER JOIN and LEFT JOIN
Part: SQL basics
Where: WORK (SQL Server 2017, temporary tables only)
Time: 2 to 3 blocks of 33:33 (an estimate, not measured)

## Goal
Combine two tables. Know when rows go missing and when rows multiply. Check the row count after every join.

## Look first
Data lives in more than one table. An order row holds a CustomerID, but the customer name lives in another table. A join puts the rows of two tables side by side.

A join needs a rule that says which rows belong together. The rule is the `ON` part. It usually compares an ID in one table with the same ID in the other table.

`#Shipments` has one row for each parcel. Some orders have no parcel and some orders have two parcels. Run the SETUP block and the query below.

```sql
SELECT COUNT(*) FROM #Shipments;
```

You must see 85000. There are 100000 orders. Remember these two numbers.

## Build
You can stop after any step. Save with Ctrl and S, and continue in the next block.

Write all your code under the line `-- YOUR CODE STARTS HERE` in `work.sql`. Keep the `-- Step N` lines. Write your query under each one.
The last `SELECT` under a step is the answer that the checker reads.

### Step 1: INNER JOIN
New idea: `INNER JOIN` keeps the pairs of rows that match the `ON` rule. A table alias is a short name, for example `AS o`. It makes the query shorter. Study this small example.

```sql
SELECT c.Name, o.OrderID, o.Amount
FROM (VALUES (1, 'Ann'), (2, 'Raj'), (3, 'Eve')) AS c(CustomerID, Name)
INNER JOIN (VALUES (10, 1, 50), (11, 1, 20), (12, 2, 30), (13, 4, 15)) AS o(OrderID, CustomerID, Amount)
    ON o.CustomerID = c.CustomerID;
```

You must see 3 rows: Ann with 50, Ann with 20 and Raj with 30. Eve has no order. Order 13 has no customer.

1. Write a query that starts with `FROM #Orders AS o`.
2. Add `INNER JOIN #Customers AS c ON c.CustomerID = o.CustomerID`.
3. Show `o.OrderID`, `c.Country` and `o.Amount`.
4. Run it. You must see 100000 rows. Every order has one customer, so no row is lost.

If you write `CustomerID` without `o.` or `c.`, you see error 209: `Ambiguous column name 'CustomerID'.` Both tables have this column. Write the alias before the name.
If you use an alias that does not exist, you see error 4104: `The multi-part identifier "x.Country" could not be bound.` Check the alias spelling.

### Step 2: Rows go missing
New idea: an `INNER JOIN` drops every row that has no match. You do not see an error. The row count is the only warning.
Compare the row counts before and after a join. A shorter result can be correct, but you must know why.

1. Write a query on `#Orders AS o`. Add `INNER JOIN #Shipments AS s ON s.OrderID = o.OrderID`.
2. Show one value: `COUNT(DISTINCT o.OrderID)` with the name `OrdersWithParcel`.
3. Run it. You must see 80000. This is 20000 less than the 100000 orders.

### Step 3: LEFT JOIN keeps every left row
New idea: `LEFT JOIN` keeps every row of the left table. When there is no match, the columns of the right table are NULL. The left table is the table before the word `JOIN`.
To find rows that have no match, keep the rows where a right column `IS NULL`.

```sql
SELECT c.Name, o.OrderID
FROM (VALUES (1, 'Ann'), (2, 'Raj'), (3, 'Eve')) AS c(CustomerID, Name)
LEFT JOIN (VALUES (10, 1, 50), (11, 1, 20), (12, 2, 30), (13, 4, 15)) AS o(OrderID, CustomerID, Amount)
    ON o.CustomerID = c.CustomerID
WHERE o.OrderID IS NULL;
```

You must see 1 row: Eve with a NULL OrderID.

1. Write a query on `#Orders AS o`. Add `LEFT JOIN #Shipments AS s ON s.OrderID = o.OrderID`.
2. Keep the rows where `s.ShipmentID IS NULL`.
3. Show `o.Status` and `COUNT(*)` as `Orders`. Add `GROUP BY o.Status`.
4. Run it. You must see 2 rows: cancelled with 10000 and returned with 10000.

### Step 4: Rows multiply
New idea: when one left row matches two right rows, the left row appears two times. The result has more rows than the left table. This is normal for a one-to-many join, but it breaks counts and totals.

```sql
SELECT c.Name, COUNT(*) AS Wrong
FROM (VALUES (1, 'Ann'), (2, 'Raj'), (3, 'Eve')) AS c(CustomerID, Name)
LEFT JOIN (VALUES (10, 1, 50), (11, 1, 20), (12, 2, 30), (13, 4, 15)) AS o(OrderID, CustomerID, Amount)
    ON o.CustomerID = c.CustomerID
GROUP BY c.Name;
```

You must see Ann 2, Raj 1 and Eve 1. Eve has no order, but `COUNT(*)` counts her NULL row as 1.
A `CROSS JOIN` has no `ON` rule. It pairs every left row with every right row.

An `INNER JOIN` with no `ON` rule is a syntax error. The 3 customers and 4 orders give 12 pairs. Never run a cross join on big tables.

1. Write a query on `#Orders AS o` with `LEFT JOIN #Shipments AS s ON s.OrderID = o.OrderID`.
2. Show `COUNT(*)` as `JoinedRows` and `COUNT(DISTINCT o.OrderID)` as `DistinctOrders`.
3. Run it. You must see 105000 and 100000.
4. Compare. The 5000 extra rows come from the 5000 orders with two parcels.

### Step 5: Get one row per order again
New idea: use `GROUP BY` on the left key to get one row for each left row. `COUNT(s.ShipmentID)` counts only the matches, because it skips NULL.

```sql
SELECT c.Name, COUNT(o.OrderID) AS Orders
FROM (VALUES (1, 'Ann'), (2, 'Raj'), (3, 'Eve')) AS c(CustomerID, Name)
LEFT JOIN (VALUES (10, 1, 50), (11, 1, 20), (12, 2, 30), (13, 4, 15)) AS o(OrderID, CustomerID, Amount)
    ON o.CustomerID = c.CustomerID
GROUP BY c.Name;
```

You must see Ann 2, Raj 1 and Eve 0.

1. Write a query on `#Orders AS o` with `LEFT JOIN #Shipments AS s ON s.OrderID = o.OrderID`.
2. Show `o.OrderID` and `COUNT(s.ShipmentID)` as `Parcels`.
3. Add `GROUP BY o.OrderID`.
4. Run it. You must see 100000 rows. The Parcels values add up to 85000.

### Step 6: Your problem, from a blank space
This step has no instructions for the code. It is normal to feel stuck. Use the card.

**The request:** The team wants the value of the orders that have no parcel. For each country, show the number of these orders and their total.

Save the result in `#Answer` with the columns `Country`, `Orders`, `TotalAmount`. Start with `DROP TABLE IF EXISTS #Answer;`.
You must see 2 rows in `SELECT COUNT(*) FROM #Answer;`.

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

1. Why does an `INNER JOIN` give 80000 orders but a `LEFT JOIN` keeps 100000?
2. Why does the `LEFT JOIN` give 105000 rows, and how do you get back to 100000?

## Check
Type `python go.py check` in the black window. The checker runs your file on a test copy of the data.
This checker is for practice only. It uses DuckDB, not SQL Server. It can accept code that SQL Server rejects.

The lesson passes only when `selftest.sql` shows `LESSON PASSED` on SQL Server.

1. Open a NEW query window in SSMS. Open `selftest.sql` in it.
2. In `work.sql`, copy everything under the line `-- YOUR CODE STARTS HERE`.
3. Paste it between the lines `-- PASTE START` and `-- PASTE END`.
4. Press F5. Look at the LAST two grids.

`FAIL` or `NOT RUN` tells you what to fix. A red error message is also useful. Read its first line.
