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

-- Step 1: OrderID, Country, Amount for every order. Join #Orders to #Customers (100000 rows).


-- Step 2: one row: OrdersWithParcel = number of different orders that have a shipment (INNER JOIN).


-- Step 3: orders with no shipment, grouped by Status: Status, Orders (LEFT JOIN, 2 rows).


-- Step 4: one row: JoinedRows (COUNT(*)) and DistinctOrders after LEFT JOIN of #Orders to #Shipments.


-- Step 5: one row per order: OrderID, Parcels (COUNT of ShipmentID). 100000 rows.


-- Step 6: YOUR PROBLEM. Read Step 6 in README.md. Save the result in #Answer.
-- Columns: Country, Orders, TotalAmount
-- CARD understand:
-- CARD plan:
-- CARD carry out:
-- CARD look back:



-- EXPLAIN: (Write 2 to 4 sentences here. The README has the questions.)
