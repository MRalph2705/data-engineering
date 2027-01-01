-- selftest.sql for lesson 018 (SQL Server 2017, temporary tables only, no admin rights)
--
-- HOW TO USE
--   1. Open this file in a NEW query window.
--   2. In work.sql, copy everything under the line  -- YOUR CODE STARTS HERE
--   3. Paste it between PASTE START and PASTE END. Do not paste the SETUP block. Do not paste GO.
--   4. Press F5. Read the LAST two grids. The last one says LESSON PASSED or NOT PASSED.
-- The checks compare totals of your saved tables. They do not contain the answer.
-- NOT RUN means that a table is missing. It is not a pass.

SET NOCOUNT ON;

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

DROP TABLE IF EXISTS #LatestOrder;
DROP TABLE IF EXISTS #TopThree;
DROP TABLE IF EXISTS #Answer;

-- PASTE START


-- PASTE END

DROP TABLE IF EXISTS #Report;
CREATE TABLE #Report (Step INT IDENTITY(1, 1), CheckName VARCHAR(100), Status VARCHAR(7), Detail VARCHAR(250));

IF OBJECT_ID('tempdb..#LatestOrder') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#LatestOrder exists', 'NOT RUN', 'There is no table #LatestOrder. Did you paste your code, with INTO #LatestOrder?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('CustomerID'), ('OrderID'), ('OrderDate')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#LatestOrder') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#LatestOrder columns', 'FAIL', 'The columns must be: CustomerID, OrderID, OrderDate.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #LatestOrder;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#LatestOrder: the number of rows'', CASE WHEN @v = ''2000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 2000.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([CustomerID] AS BIGINT))) FROM #LatestOrder;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#LatestOrder: the numbers in CustomerID'', CASE WHEN @v = ''2001000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 2001000.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([OrderID] AS BIGINT))) FROM #LatestOrder;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#LatestOrder: the numbers in OrderID'', CASE WHEN @v = ''117325000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 117325000.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [OrderDate]) AS BIGINT))) FROM #LatestOrder;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#LatestOrder: the dates in OrderDate'', CASE WHEN @v = ''18974610'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 18974610.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([CustomerID] AS DECIMAL(18, 2)) * CAST([OrderID] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #LatestOrder;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#LatestOrder: CustomerID and OrderID in the same rows'', CASE WHEN @v = ''116879898000.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 116879898000.00.''));
    ';
END

IF OBJECT_ID('tempdb..#TopThree') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#TopThree exists', 'NOT RUN', 'There is no table #TopThree. Did you paste your code, with INTO #TopThree?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('OrderID'), ('Amount'), ('RankNo')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#TopThree') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#TopThree columns', 'FAIL', 'The columns must be: OrderID, Amount, RankNo.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #TopThree;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopThree: the number of rows'', CASE WHEN @v = ''6'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 6.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([OrderID] AS BIGINT))) FROM #TopThree;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopThree: the numbers in OrderID'', CASE WHEN @v = ''274324'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 274324.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Amount] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #TopThree;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopThree: the numbers in Amount'', CASE WHEN @v = ''3029.88'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 3029.88.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([RankNo] AS BIGINT))) FROM #TopThree;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopThree: the numbers in RankNo'', CASE WHEN @v = ''12'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 12.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([OrderID] AS DECIMAL(18, 2)) * CAST([RankNo] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #TopThree;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopThree: OrderID and RankNo in the same rows'', CASE WHEN @v = ''556756.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 556756.00.''));
    ';
END

IF OBJECT_ID('tempdb..#Answer') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Answer exists', 'NOT RUN', 'There is no table #Answer. Did you paste your code, with INTO #Answer?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('CustomerID'), ('OrderID'), ('OrderDate')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#Answer') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Answer columns', 'FAIL', 'The columns must be: CustomerID, OrderID, OrderDate.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the number of rows'', CASE WHEN @v = ''400'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 400.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([CustomerID] AS BIGINT))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the numbers in CustomerID'', CASE WHEN @v = ''401000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 401000.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([OrderID] AS BIGINT))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the numbers in OrderID'', CASE WHEN @v = ''16455400'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 16455400.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [OrderDate]) AS BIGINT))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the dates in OrderDate'', CASE WHEN @v = ''3509060'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 3509060.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([CustomerID] AS DECIMAL(18, 2)) * CAST([OrderID] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: CustomerID and OrderID in the same rows'', CASE WHEN @v = ''16456206000.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 16456206000.00.''));
    ';
END

SELECT CheckName, Status, Detail FROM #Report ORDER BY Step;

SELECT CASE WHEN EXISTS (SELECT 1 FROM #Report WHERE Status <> 'PASS') THEN 'NOT PASSED' ELSE 'LESSON PASSED' END AS Result;
