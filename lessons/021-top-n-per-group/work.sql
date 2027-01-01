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
-- SETUP-END

-- YOUR CODE STARTS HERE
-- Step 1: save #TopRN (CustomerID, OrderID, Amount, RowNo): the 3 largest orders of each customer. Use ROW_NUMBER. 6000 rows.
-- Step 2: save #TopApply (CustomerID, OrderID, Amount): the same orders. Use CROSS APPLY (SELECT TOP 3 ...). 6000 rows.
-- Step 3: save #SameCheck (DiffRows): how many rows are in one of the two tables and not in the other. One number.
-- Step 4: save #TopTies (CustomerID, OrderID, Amount, RankNo): every order whose rank is 3 or better. Use RANK.
-- Break ties with OrderID (smaller first) in Steps 1 and 2.
-- End every statement with a semicolon.



-- Step 5: YOUR PROBLEM. Read Step 5 in README.md. Save the result in #Answer.
-- Columns: Country, OrderID, Amount
-- CARD understand:
-- CARD plan:
-- CARD carry out:
-- CARD look back:



-- EXPLAIN: (Write 3 to 6 sentences here. The README has the questions.)
