-- selftest.sql for lesson 023 (SQL Server 2017, temporary tables only)
--
-- HOW TO USE
--   1. Write your two queries in work.sql first. Run them in SSMS and check the results.
--   2. Paste your correlated query between the two PASTE 1 lines below.
--      Paste your window query between the two PASTE 2 lines.
--      Each one must be a SELECT ... INTO #AvgCorrelated (or #AvgWindow) FROM #Sample, as in work.sql. Do not paste GO.
--      Paste your Step 6 code between the two PASTE 3 lines. The last grid must say LESSON PASSED.
--   3. Select ALL of this file and press F5.
--   4. Read the first grid (CheckName, Status, Detail): each line is PASS, FAIL, NOT RUN or NOTE. Read the second grid (Name, Value).
--      Also look at the Messages tab.
--      In the Messages tab, find "logical reads" for the table #Sample.
--   5. Paste the four numbers into the MEASURED lines at the bottom of work.sql. Send the first grid to your teacher.
--
-- NOT RUN means: a result table does not exist, or the counter did not move. It is not a failure.
-- NOTE means: the window way did not read fewer pages. This is not a failure. SQL Server 2017 often turns the correlated
--   subquery into a hash join (about two scans), and the window plan adds reads of a worktable.
-- The STATISTICS IO lines for #Sample in the Messages tab are the numbers to trust. The reads in the grid come from
--   sys.dm_exec_requests inside one batch, and that counter can lag.
-- The reads come from sys.dm_exec_requests.logical_reads for your own session. The times are in milliseconds.
-- The numbers depend on your server. Times in DuckDB are NOT times in SQL Server.

SET NOCOUNT ON;
SET STATISTICS IO ON;
SET STATISTICS TIME ON;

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

DROP TABLE IF EXISTS #AvgCorrelated;
DROP TABLE IF EXISTS #AvgWindow;
DROP TABLE IF EXISTS #Answer;
DROP TABLE IF EXISTS #Report;
CREATE TABLE #Report (Step INT IDENTITY(1, 1), CheckName VARCHAR(80), Status VARCHAR(7), Detail VARCHAR(250));

DECLARE @r0 BIGINT, @r1 BIGINT, @t0 DATETIME2;
DECLARE @CorrReads BIGINT, @WinReads BIGINT, @CorrMs INT, @WinMs INT;
DECLARE @n1 INT, @n2 INT, @diff INT;

SELECT @r0 = logical_reads FROM sys.dm_exec_requests WHERE session_id = @@SPID;
SET @t0 = SYSDATETIME();
-- PASTE 1 START
-- PASTE 1 END
SET @CorrMs = DATEDIFF(MILLISECOND, @t0, SYSDATETIME());
SELECT @r1 = logical_reads FROM sys.dm_exec_requests WHERE session_id = @@SPID;
SET @CorrReads = @r1 - @r0;

SELECT @r0 = logical_reads FROM sys.dm_exec_requests WHERE session_id = @@SPID;
SET @t0 = SYSDATETIME();
-- PASTE 2 START
-- PASTE 2 END
SET @WinMs = DATEDIFF(MILLISECOND, @t0, SYSDATETIME());
SELECT @r1 = logical_reads FROM sys.dm_exec_requests WHERE session_id = @@SPID;
SET @WinReads = @r1 - @r0;

IF OBJECT_ID('tempdb..#AvgCorrelated') IS NULL OR OBJECT_ID('tempdb..#AvgWindow') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('Both result tables exist', 'NOT RUN', 'Paste both queries between the PASTE lines. Each must create #AvgCorrelated or #AvgWindow.');
END
ELSE
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('Both result tables exist', 'PASS', '#AvgCorrelated and #AvgWindow exist.');

    SELECT @n1 = COUNT(*) FROM #AvgCorrelated;
    SELECT @n2 = COUNT(*) FROM #AvgWindow;
    INSERT INTO #Report (CheckName, Status, Detail)
    SELECT 'Both tables have 5000 rows',
           CASE WHEN @n1 = 5000 AND @n2 = 5000 THEN 'PASS' ELSE 'FAIL' END,
           CONCAT('correlated: ', @n1, ' rows. window: ', @n2, ' rows.');

    SELECT @diff = (SELECT COUNT(*) FROM (SELECT OrderID, AvgBefore FROM #AvgCorrelated
                                          EXCEPT
                                          SELECT OrderID, AvgBefore FROM #AvgWindow) AS a)
                 + (SELECT COUNT(*) FROM (SELECT OrderID, AvgBefore FROM #AvgWindow
                                          EXCEPT
                                          SELECT OrderID, AvgBefore FROM #AvgCorrelated) AS b);
    INSERT INTO #Report (CheckName, Status, Detail)
    SELECT 'The two ways give the same rows',
           CASE WHEN @diff = 0 THEN 'PASS' ELSE 'FAIL' END,
           CONCAT(@diff, ' rows are in one table and not in the other.');

    IF @CorrReads IS NULL OR @WinReads IS NULL OR @CorrReads <= 0 OR @WinReads <= 0
    BEGIN
        INSERT INTO #Report (CheckName, Status, Detail)
        VALUES ('The window way reads fewer pages (advisory)', 'NOT RUN', 'The counter did not move. Read "logical reads" in the Messages tab instead.');
    END
    ELSE
    BEGIN
        INSERT INTO #Report (CheckName, Status, Detail)
        SELECT 'The window way reads fewer pages (advisory)',
               CASE WHEN @WinReads < @CorrReads THEN 'PASS' ELSE 'NOTE' END,
               CONCAT('correlated: ', @CorrReads, ' reads. window: ', @WinReads, ' reads.',
                      CASE WHEN @WinReads < @CorrReads THEN '' ELSE ' SQL Server can turn the subquery into a hash join. This is not a fault.' END);
    END
END

-- Step 6: your problem. Paste your Step 6 code (with INTO #Answer) between the PASTE 3 lines.
-- PASTE 3 START
-- PASTE 3 END

IF OBJECT_ID('tempdb..#Answer') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Answer exists', 'NOT RUN', 'There is no table #Answer. Did you paste your code, with INTO #Answer?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('OrderID'), ('MaxBefore')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#Answer') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Answer columns', 'FAIL', 'The columns must be: OrderID, MaxBefore.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the number of rows'', CASE WHEN @v = ''5000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 5000.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([OrderID] AS BIGINT))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the numbers in OrderID'', CASE WHEN @v = ''250052500'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 250052500.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([MaxBefore] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the numbers in MaxBefore'', CASE WHEN @v = ''2217756.50'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 2217756.50.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([OrderID] AS DECIMAL(18, 2)) * CAST([MaxBefore] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: OrderID and MaxBefore in the same rows'', CASE WHEN @v = ''111205043055.50'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 111205043055.50.''));
    ';
END

SELECT Step, CheckName, Status, Detail FROM #Report ORDER BY Step;

SELECT 'correlated_reads' AS Name, @CorrReads AS Value
UNION ALL SELECT 'window_reads', @WinReads
UNION ALL SELECT 'correlated_ms', @CorrMs
UNION ALL SELECT 'window_ms', @WinMs;

SELECT CASE WHEN EXISTS (SELECT 1 FROM #Report WHERE Status IN ('FAIL', 'NOT RUN') AND CheckName NOT LIKE '%advisory%') THEN 'NOT PASSED' ELSE 'LESSON PASSED' END AS Result;
