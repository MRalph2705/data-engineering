-- SETUP-BEGIN  (Run this block first. It builds the practice tables. Do not edit it.)
DROP TABLE IF EXISTS #Customers;
DROP TABLE IF EXISTS #Orders;

WITH d(x) AS (SELECT 0 UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9),
n AS (
    SELECT a.x + 10 * b.x + 100 * c.x + 1000 * e.x + 10000 * f.x + 1 AS n
    FROM d AS a CROSS JOIN d AS b CROSS JOIN d AS c CROSS JOIN d AS e CROSS JOIN d AS f
)
SELECT n AS CustomerID,
       CASE n % 5 WHEN 0 THEN 'UK' WHEN 1 THEN 'France' WHEN 2 THEN 'Spain' WHEN 3 THEN 'Italy' ELSE 'Germany' END AS Country,
       DATEADD(DAY, n % 365, CAST('2023-01-01' AS DATE)) AS SignupDate
INTO #Customers
FROM n
WHERE n <= 2000;

WITH d(x) AS (SELECT 0 UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9),
n AS (
    SELECT a.x + 10 * b.x + 100 * c.x + 1000 * e.x + 10000 * f.x + 1 AS n
    FROM d AS a CROSS JOIN d AS b CROSS JOIN d AS c CROSS JOIN d AS e CROSS JOIN d AS f
)
SELECT n AS OrderID,
       (n * 7919) % 2000 + 1 AS CustomerID,
       DATEADD(DAY, n % 730, CAST('2024-01-01' AS DATE)) AS OrderDate,
       CASE n % 10 WHEN 0 THEN 'cancelled' WHEN 1 THEN 'returned' ELSE 'shipped' END AS Status,
       CAST(((n * 37) % 50000) / 100.0 + 5 AS DECIMAL(10, 2)) AS Amount
INTO #Orders
FROM n;
DROP TABLE IF EXISTS #Sample;

SELECT OrderID, CustomerID, OrderDate, Amount
INTO #Sample
FROM #Orders
WHERE CustomerID <= 100;
-- SETUP-END

-- YOUR CODE STARTS HERE
-- Step 1: save #AvgCorrelated (OrderID, AvgBefore) from #Sample. Use a correlated subquery. 5000 rows.
-- Step 2: save #AvgWindow (OrderID, AvgBefore) from #Sample. Use AVG() OVER (... ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING).
-- Step 3: save #DiffCount (DiffRows): the number of rows that are in one table and not in the other. Must be 0.
-- AvgBefore is the average Amount of the EARLIER orders of the same customer, rounded to 2 decimals.
-- Earlier means: a smaller OrderDate, or the same OrderDate and a smaller OrderID. The first order has no earlier order, so NULL.
-- End every statement with a semicolon.



-- Step 6: YOUR PROBLEM. Read Step 6 in README.md. Save the result in #Answer.
-- Columns: OrderID, MaxBefore
-- CARD understand:
-- CARD plan:
-- CARD carry out:
-- CARD look back:



-- MEASURED (optional): paste the numbers that selftest.sql prints. Leave a value empty when you did not run it.
-- correlated_reads =
-- window_reads =
-- correlated_ms =
-- window_ms =

-- EXPLAIN: (Write 2 to 4 sentences here. The README has the questions.)
