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

-- Extra table: #Contacts (one row per customer, with text columns).
DROP TABLE IF EXISTS #Contacts;

SELECT CustomerID, FirstName, LastName,
       LOWER(CONCAT(FirstName, '.', LastName, CustomerID, '@', Domain)) AS Email,
       CASE WHEN CustomerID % 100 = 0 THEN 'unknown' ELSE CONVERT(VARCHAR(10), SignupDate, 23) END AS SignupText
INTO #Contacts
FROM (
    SELECT CustomerID, SignupDate,
           CASE CustomerID % 4 WHEN 0 THEN 'Anna' WHEN 1 THEN 'Raj' WHEN 2 THEN 'Eve' ELSE 'Tom' END AS FirstName,
           CASE CustomerID % 3 WHEN 0 THEN 'Smith' WHEN 1 THEN 'Khan' ELSE 'Lopez' END AS LastName,
           CASE CustomerID % 7 WHEN 0 THEN 'school.edu' WHEN 1 THEN 'work.org' WHEN 2 THEN 'work.org' ELSE 'mail.com' END AS Domain
    FROM #Customers
) AS x;
-- SETUP-END

-- YOUR CODE STARTS HERE
-- Keep the '-- Step N' lines. Write your query under each one. End every statement with a semicolon.
-- The LAST SELECT under each step is the answer that the checker reads.

-- Step 1: orders per year and month: OrderYear, OrderMonth, Orders (24 rows). Use DATEPART.


-- Step 2: one row: LastThirtyDays = orders from 30 days before 2025-07-01 up to (not including) 2025-07-01.


-- Step 3: orders per month: MonthStart (DATEFROMPARTS), Orders (24 rows).


-- Step 4: contacts whose email is longer than 22 characters: CustomerID, Short (LEFT(LastName, 3)), EmailLength (LEN) (384 rows).


-- Step 5: for each contact: CustomerID, Email, UserName (before the @) and Domain (after the @). 2000 rows.


-- Step 6: contacts 1, 2 and 3: CustomerID, FullName (CONCAT of FirstName, a space and LastName). 3 rows.


-- Step 7: contacts with an email at work.org and a last name that starts with K: CustomerID, Email (LIKE) (191 rows).


-- Step 8: contacts whose SignupText is not a date: CustomerID, SignupText, SignupDate (TRY_CONVERT). 20 rows.


-- Step 9 (optional): orders 1, 2 and 3: OrderID, IsoDate (CONVERT with style 23). 3 rows.


-- Step 10: YOUR PROBLEM. Read Step 10 in README.md. Save the result in #Answer.
-- Columns: MonthStart, Orders
-- CARD understand:
-- CARD plan:
-- CARD carry out:
-- CARD look back:



-- EXPLAIN: (Write 2 to 4 sentences here. The README has the questions.)
