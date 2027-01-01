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

-- Extra table: #Shipments (one row per parcel. Some orders have no parcel and some have two).
DROP TABLE IF EXISTS #Shipments;

SELECT OrderID * 10 AS ShipmentID,
       OrderID,
       DATEADD(DAY, 2, OrderDate) AS ShipDate,
       CASE OrderID % 3 WHEN 0 THEN NULL WHEN 1 THEN 'DHL' ELSE 'UPS' END AS Carrier,
       CASE WHEN OrderID % 4 = 0 THEN NULL ELSE CAST((OrderID % 9) * 0.75 AS DECIMAL(10, 2)) END AS ExtraFee
INTO #Shipments
FROM #Orders
WHERE Status = 'shipped'
UNION ALL
SELECT OrderID * 10 + 1, OrderID, DATEADD(DAY, 5, OrderDate), 'UPS', CAST(1.50 AS DECIMAL(10, 2))
FROM #Orders
WHERE Status = 'shipped' AND OrderID % 20 = 2;
-- SETUP-END

-- YOUR CODE STARTS HERE
-- Keep the '-- Step N' lines. Write your query under each one. End every statement with a semicolon.
-- The LAST SELECT under each step is the answer that the checker reads.

-- Step 1: one row: AboveAverage = number of orders with Amount over the average Amount.


-- Step 2: customers with an order over 504.9: CustomerID, Country. Use IN with a subquery. Sort by CustomerID (9 rows).


-- Step 3: one row: NoBigOrder = customers with no order over 504.9. Use NOT IN (1991). Then add UNION ALL SELECT NULL (0) and remove it again.


-- Step 4: one row: NoParcel = orders with no shipment. Use NOT EXISTS.


-- Step 5: one row: AboveOwnAverage = orders with Amount over the average Amount of the same customer. Use a correlated subquery (48000).


-- Step 6: one row: AvgCustomerTotal = average of the customer totals. Use a subquery in FROM.


-- Step 7: one row: AboveAverageCustomers = customers whose total is over the average total. Use two CTEs.


-- Step 8: YOUR PROBLEM. Read Step 8 in README.md. Save the result in #Answer.
-- Columns: CustomerID, Total
-- CARD understand:
-- CARD plan:
-- CARD carry out:
-- CARD look back:



-- EXPLAIN: (Write 2 to 4 sentences here. The README has the questions.)
