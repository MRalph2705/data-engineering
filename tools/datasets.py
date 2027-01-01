"""Shared practice data, built INSIDE the SQL script. No files and no admin rights are needed.

    python tools/datasets.py orders      print the SETUP block for #Customers (2000 rows) and #Orders (100000 rows)

The same text runs in SSMS on SQL Server 2017 and in the DuckDB stand-in. The data is the same every time.
"""
import sys

DIGITS = "d(x) AS (SELECT 0 UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9)"

ORDERS = f"""-- SETUP-BEGIN  (Run this block first. It builds the practice tables. Do not edit it.)
DROP TABLE IF EXISTS #Customers;
DROP TABLE IF EXISTS #Orders;

WITH {DIGITS},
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

WITH {DIGITS},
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
"""

BLOCKS = {"orders": ORDERS}

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "orders"
    print(BLOCKS[name])
