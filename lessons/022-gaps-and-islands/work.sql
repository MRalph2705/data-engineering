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
DROP TABLE IF EXISTS #Logins;

WITH d(x) AS (SELECT 0 UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9),
n AS (
    SELECT a.x * 10 + b.x AS n
    FROM d AS a CROSS JOIN d AS b
    WHERE a.x * 10 + b.x < 45
),
u(UserID) AS (SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3),
dup(k) AS (SELECT 1 UNION ALL SELECT 2)
SELECT u.UserID, DATEADD(DAY, n.n, CAST('2025-03-01' AS DATE)) AS LoginDate
INTO #Logins
FROM n CROSS JOIN u CROSS JOIN dup
WHERE (n.n * n.n + n.n * u.UserID + u.UserID * 5) % 29 < 19
  AND (dup.k = 1 OR (n.n + u.UserID) % 4 = 0);
-- SETUP-END

-- YOUR CODE STARTS HERE
-- Step 1: save #LoginDays (UserID, LoginDate): one row for each user and day. Remove the duplicates.
-- Step 2: save #Islands (UserID, StartDate, EndDate, Days): each run of consecutive days. Use the ROW_NUMBER difference trick.
-- Step 3: save #Gaps (UserID, GapStart, GapEnd, MissingDays): each run of days without a login, between two logins.
-- Step 4: save #BrokenIslands (BrokenCount): the number of islands you get when you do NOT remove the duplicates. One number.
-- End every statement with a semicolon.



-- Step 5: YOUR PROBLEM. Read Step 5 in README.md. Save the result in #Answer.
-- Columns: UserID, StartDate, Days
-- CARD understand:
-- CARD plan:
-- CARD carry out:
-- CARD look back:



-- EXPLAIN: (Write 2 to 4 sentences here. The README has the questions.)
