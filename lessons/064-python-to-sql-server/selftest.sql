-- selftest.sql for lesson 064. Run in SSMS on YOUR OWN server. One batch. Temporary tables only.
-- Type the two numbers from your LIVE_LINE here, then press F5.
DECLARE @PyRows INT = NULL;
DECLARE @PyNorth INT = NULL;

-- SQL Server builds the same rows on its own and compares.
SET NOCOUNT ON;
DROP TABLE IF EXISTS #Expected;

WITH d(x) AS (SELECT 0 UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4
              UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9),
n AS (SELECT a.x + 10 * b.x + 100 * c.x + 1000 * e.x + 1 AS n
      FROM d AS a CROSS JOIN d AS b CROSS JOIN d AS c CROSS JOIN d AS e)
SELECT n AS OrderID,
       CASE (n - 1) % 4 WHEN 0 THEN 'north' WHEN 1 THEN 'south' WHEN 2 THEN 'east' ELSE 'west' END AS Region,
       n % 50 + 1 + CASE WHEN n >= 901 THEN 1 ELSE 0 END AS Amount
INTO #Expected
FROM n
WHERE n <= 1100;

DECLARE @Rows INT = (SELECT COUNT(*) FROM #Expected);
DECLARE @North INT = (SELECT SUM(Amount) FROM #Expected WHERE Region = 'north');
DECLARE @Status VARCHAR(10) =
    CASE WHEN @PyRows IS NULL OR @PyNorth IS NULL THEN 'NOT RUN'
         WHEN @PyRows = @Rows AND @PyNorth = @North THEN 'PASS'
         ELSE 'FAIL' END;

SELECT CONCAT(@Status, ' ssms rows=', @PyRows, ' north=', @PyNorth) AS CopyThisLine;
DROP TABLE IF EXISTS #Expected;
