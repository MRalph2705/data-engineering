-- selftest.sql for lesson 019 (SQL Server 2017, temporary tables only, no admin rights)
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

DROP TABLE IF EXISTS #DailySales;
DROP TABLE IF EXISTS #RunningSales;
DROP TABLE IF EXISTS #TieDemo;
DROP TABLE IF EXISTS #Moving7;
DROP TABLE IF EXISTS #Answer;

-- PASTE START


-- PASTE END

DROP TABLE IF EXISTS #Report;
CREATE TABLE #Report (Step INT IDENTITY(1, 1), CheckName VARCHAR(100), Status VARCHAR(7), Detail VARCHAR(250));

IF OBJECT_ID('tempdb..#DailySales') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#DailySales exists', 'NOT RUN', 'There is no table #DailySales. Did you paste your code, with INTO #DailySales?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('OrderDate'), ('Orders'), ('Sales')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#DailySales') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#DailySales columns', 'FAIL', 'The columns must be: OrderDate, Orders, Sales.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #DailySales;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#DailySales: the number of rows'', CASE WHEN @v = ''730'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 730.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [OrderDate]) AS BIGINT))) FROM #DailySales;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#DailySales: the dates in OrderDate'', CASE WHEN @v = ''6665265'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 6665265.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([Orders] AS BIGINT))) FROM #DailySales;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#DailySales: the numbers in Orders'', CASE WHEN @v = ''100000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 100000.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Sales] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #DailySales;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#DailySales: the numbers in Sales'', CASE WHEN @v = ''25499500.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 25499500.00.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Orders] AS DECIMAL(18, 2)) * CAST([Sales] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #DailySales;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#DailySales: Orders and Sales in the same rows'', CASE WHEN @v = ''3493084448.40'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 3493084448.40.''));
    ';
END

IF OBJECT_ID('tempdb..#RunningSales') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#RunningSales exists', 'NOT RUN', 'There is no table #RunningSales. Did you paste your code, with INTO #RunningSales?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('OrderDate'), ('Sales'), ('RunningSales')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#RunningSales') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#RunningSales columns', 'FAIL', 'The columns must be: OrderDate, Sales, RunningSales.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #RunningSales;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#RunningSales: the number of rows'', CASE WHEN @v = ''730'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 730.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [OrderDate]) AS BIGINT))) FROM #RunningSales;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#RunningSales: the dates in OrderDate'', CASE WHEN @v = ''6665265'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 6665265.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Sales] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #RunningSales;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#RunningSales: the numbers in Sales'', CASE WHEN @v = ''25499500.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 25499500.00.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([RunningSales] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #RunningSales;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#RunningSales: the numbers in RunningSales'', CASE WHEN @v = ''9319701114.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 9319701114.00.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Sales] AS DECIMAL(18, 2)) * CAST([RunningSales] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #RunningSales;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#RunningSales: Sales and RunningSales in the same rows'', CASE WHEN @v = ''325557624947852.12'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 325557624947852.12.''));
    ';
END

IF OBJECT_ID('tempdb..#TieDemo') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#TieDemo exists', 'NOT RUN', 'There is no table #TieDemo. Did you paste your code, with INTO #TieDemo?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('OrderID'), ('OrderDate'), ('Amount'), ('RunDefault'), ('RunRows')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#TieDemo') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#TieDemo columns', 'FAIL', 'The columns must be: OrderID, OrderDate, Amount, RunDefault, RunRows.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #TieDemo;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TieDemo: the number of rows'', CASE WHEN @v = ''410'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 410.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([OrderID] AS BIGINT))) FROM #TieDemo;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TieDemo: the numbers in OrderID'', CASE WHEN @v = ''20402451'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 20402451.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [OrderDate]) AS BIGINT))) FROM #TieDemo;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TieDemo: the dates in OrderDate'', CASE WHEN @v = ''3594471'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 3594471.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Amount] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #TieDemo;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TieDemo: the numbers in Amount'', CASE WHEN @v = ''104956.87'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 104956.87.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([RunDefault] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #TieDemo;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TieDemo: the numbers in RunDefault'', CASE WHEN @v = ''28708676.72'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 28708676.72.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([RunRows] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #TieDemo;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TieDemo: the numbers in RunRows'', CASE WHEN @v = ''21453840.76'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 21453840.76.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([OrderID] AS DECIMAL(18, 2)) * CAST([RunRows] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #TieDemo;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TieDemo: OrderID and RunRows in the same rows'', CASE WHEN @v = ''1185699388497.71'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 1185699388497.71.''));
    ';
END

IF OBJECT_ID('tempdb..#Moving7') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Moving7 exists', 'NOT RUN', 'There is no table #Moving7. Did you paste your code, with INTO #Moving7?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('OrderDate'), ('Sales'), ('DaysInWindow'), ('Moving7')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#Moving7') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Moving7 columns', 'FAIL', 'The columns must be: OrderDate, Sales, DaysInWindow, Moving7.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #Moving7;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Moving7: the number of rows'', CASE WHEN @v = ''730'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 730.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [OrderDate]) AS BIGINT))) FROM #Moving7;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Moving7: the dates in OrderDate'', CASE WHEN @v = ''6665265'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 6665265.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Sales] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #Moving7;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Moving7: the numbers in Sales'', CASE WHEN @v = ''25499500.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 25499500.00.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([DaysInWindow] AS BIGINT))) FROM #Moving7;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Moving7: the numbers in DaysInWindow'', CASE WHEN @v = ''5089'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 5089.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Moving7] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #Moving7;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Moving7: the numbers in Moving7'', CASE WHEN @v = ''177765754.32'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 177765754.32.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Sales] AS DECIMAL(18, 2)) * CAST([Moving7] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #Moving7;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Moving7: Sales and Moving7 in the same rows'', CASE WHEN @v = ''6209568851059.59'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 6209568851059.59.''));
    ';
END

IF OBJECT_ID('tempdb..#Answer') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Answer exists', 'NOT RUN', 'There is no table #Answer. Did you paste your code, with INTO #Answer?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('MonthStart'), ('Sales'), ('RunningSales')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#Answer') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Answer columns', 'FAIL', 'The columns must be: MonthStart, Sales, RunningSales.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the number of rows'', CASE WHEN @v = ''12'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 12.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [MonthStart]) AS BIGINT))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the dates in MonthStart'', CASE WHEN @v = ''107200'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 107200.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Sales] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the numbers in Sales'', CASE WHEN @v = ''12780629.15'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 12780629.15.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([RunningSales] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the numbers in RunningSales'', CASE WHEN @v = ''82904709.18'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 82904709.18.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Sales] AS DECIMAL(18, 2)) * CAST([RunningSales] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: Sales and RunningSales in the same rows'', CASE WHEN @v = ''88481321023414.24'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 88481321023414.24.''));
    ';
END

SELECT CheckName, Status, Detail FROM #Report ORDER BY Step;

SELECT CASE WHEN EXISTS (SELECT 1 FROM #Report WHERE Status <> 'PASS') THEN 'NOT PASSED' ELSE 'LESSON PASSED' END AS Result;
