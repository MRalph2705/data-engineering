-- selftest.sql for lesson 000. Open in SSMS, press F5. One batch. It uses one temporary table only.
SET NOCOUNT ON;
DROP TABLE IF EXISTS #Setup;

CREATE TABLE #Setup (n INT NOT NULL);
INSERT INTO #Setup (n) VALUES (1), (2), (3), (4), (5), (6), (7), (8), (9), (10);

DECLARE @Major INT = TRY_CONVERT(INT, SERVERPROPERTY('ProductMajorVersion'));
DECLARE @Total INT = (SELECT SUM(n) FROM #Setup);
DECLARE @Status VARCHAR(10) =
    CASE WHEN @Major IS NULL THEN 'NOT RUN'
         WHEN @Major >= 14 AND @Total = 55 THEN 'PASS'
         ELSE 'FAIL' END;   -- 14 is SQL Server 2017

SELECT CONCAT(@Status, ' setup version=', @Major, ' total=', @Total) AS CopyThisLine;
DROP TABLE IF EXISTS #Setup;
