-- selftest.sql for lesson 020 (SQL Server 2017, temporary tables only, no admin rights)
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

DROP TABLE IF EXISTS #MonthlySales;
DROP TABLE IF EXISTS #MonthlyChange;
DROP TABLE IF EXISTS #MonthlyAround;
DROP TABLE IF EXISTS #OrderGaps;
DROP TABLE IF EXISTS #CrossCustomer;
DROP TABLE IF EXISTS #Answer;

-- PASTE START


-- PASTE END

DROP TABLE IF EXISTS #Report;
CREATE TABLE #Report (Step INT IDENTITY(1, 1), CheckName VARCHAR(100), Status VARCHAR(7), Detail VARCHAR(250));

IF OBJECT_ID('tempdb..#MonthlySales') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#MonthlySales exists', 'NOT RUN', 'There is no table #MonthlySales. Did you paste your code, with INTO #MonthlySales?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('MonthStart'), ('Orders'), ('Sales')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#MonthlySales') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#MonthlySales columns', 'FAIL', 'The columns must be: MonthStart, Orders, Sales.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #MonthlySales;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlySales: the number of rows'', CASE WHEN @v = ''24'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 24.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [MonthStart]) AS BIGINT))) FROM #MonthlySales;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlySales: the dates in MonthStart'', CASE WHEN @v = ''218782'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 218782.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([Orders] AS BIGINT))) FROM #MonthlySales;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlySales: the numbers in Orders'', CASE WHEN @v = ''100000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 100000.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Sales] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #MonthlySales;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlySales: the numbers in Sales'', CASE WHEN @v = ''25499500.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 25499500.00.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Orders] AS DECIMAL(18, 2)) * CAST([Sales] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #MonthlySales;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlySales: Orders and Sales in the same rows'', CASE WHEN @v = ''106313509755.39'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 106313509755.39.''));
    ';
END

IF OBJECT_ID('tempdb..#MonthlyChange') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#MonthlyChange exists', 'NOT RUN', 'There is no table #MonthlyChange. Did you paste your code, with INTO #MonthlyChange?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('MonthStart'), ('Sales'), ('PrevSales'), ('Change')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#MonthlyChange') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#MonthlyChange columns', 'FAIL', 'The columns must be: MonthStart, Sales, PrevSales, Change.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #MonthlyChange;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlyChange: the number of rows'', CASE WHEN @v = ''24'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 24.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [MonthStart]) AS BIGINT))) FROM #MonthlyChange;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlyChange: the dates in MonthStart'', CASE WHEN @v = ''218782'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 218782.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Sales] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #MonthlyChange;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlyChange: the numbers in Sales'', CASE WHEN @v = ''25499500.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 25499500.00.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([PrevSales] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #MonthlyChange;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlyChange: the numbers in PrevSales'', CASE WHEN @v = ''24454923.50'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 24454923.50.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Change] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #MonthlyChange;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlyChange: the numbers in Change'', CASE WHEN @v = ''-37023.95'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need -37023.95.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Sales] AS DECIMAL(18, 2)) * CAST([Change] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #MonthlyChange;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlyChange: Sales and Change in the same rows'', CASE WHEN @v = ''-14750501723.18'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need -14750501723.18.''));
    ';
END

IF OBJECT_ID('tempdb..#MonthlyAround') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#MonthlyAround exists', 'NOT RUN', 'There is no table #MonthlyAround. Did you paste your code, with INTO #MonthlyAround?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('MonthStart'), ('Sales'), ('NextSales'), ('SalesLastYear')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#MonthlyAround') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#MonthlyAround columns', 'FAIL', 'The columns must be: MonthStart, Sales, NextSales, SalesLastYear.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #MonthlyAround;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlyAround: the number of rows'', CASE WHEN @v = ''24'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 24.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [MonthStart]) AS BIGINT))) FROM #MonthlyAround;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlyAround: the dates in MonthStart'', CASE WHEN @v = ''218782'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 218782.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Sales] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #MonthlyAround;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlyAround: the numbers in Sales'', CASE WHEN @v = ''25499500.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 25499500.00.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([NextSales] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #MonthlyAround;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlyAround: the numbers in NextSales'', CASE WHEN @v = ''24417899.55'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 24417899.55.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([SalesLastYear] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #MonthlyAround;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlyAround: the numbers in SalesLastYear'', CASE WHEN @v = ''12780629.15'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 12780629.15.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Sales] AS DECIMAL(18, 2)) * CAST([SalesLastYear] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #MonthlyAround;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#MonthlyAround: Sales and SalesLastYear in the same rows'', CASE WHEN @v = ''13553364159229.33'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 13553364159229.33.''));
    ';
END

IF OBJECT_ID('tempdb..#OrderGaps') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#OrderGaps exists', 'NOT RUN', 'There is no table #OrderGaps. Did you paste your code, with INTO #OrderGaps?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('CustomerID'), ('OrderID'), ('OrderDate'), ('PrevOrderDate'), ('DaysSincePrev')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#OrderGaps') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#OrderGaps columns', 'FAIL', 'The columns must be: CustomerID, OrderID, OrderDate, PrevOrderDate, DaysSincePrev.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #OrderGaps;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#OrderGaps: the number of rows'', CASE WHEN @v = ''100000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 100000.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([CustomerID] AS BIGINT))) FROM #OrderGaps;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#OrderGaps: the numbers in CustomerID'', CASE WHEN @v = ''100050000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 100050000.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([OrderID] AS BIGINT))) FROM #OrderGaps;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#OrderGaps: the numbers in OrderID'', CASE WHEN @v = ''5000050000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 5000050000.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [OrderDate]) AS BIGINT))) FROM #OrderGaps;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#OrderGaps: the dates in OrderDate'', CASE WHEN @v = ''913047120'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 913047120.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [PrevOrderDate]) AS BIGINT))) FROM #OrderGaps;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#OrderGaps: the dates in PrevOrderDate'', CASE WHEN @v = ''894072510'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 894072510.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([DaysSincePrev] AS BIGINT))) FROM #OrderGaps;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#OrderGaps: the numbers in DaysSincePrev'', CASE WHEN @v = ''1427300'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 1427300.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([CustomerID] AS DECIMAL(18, 2)) * CAST([DaysSincePrev] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #OrderGaps;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#OrderGaps: CustomerID and DaysSincePrev in the same rows'', CASE WHEN @v = ''1428076450.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 1428076450.00.''));
    ';
END

IF OBJECT_ID('tempdb..#CrossCustomer') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#CrossCustomer exists', 'NOT RUN', 'There is no table #CrossCustomer. Did you paste your code, with INTO #CrossCustomer?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('CrossRows')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#CrossCustomer') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#CrossCustomer columns', 'FAIL', 'The columns must be: CrossRows.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #CrossCustomer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#CrossCustomer: the number of rows'', CASE WHEN @v = ''1'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 1.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([CrossRows] AS BIGINT))) FROM #CrossCustomer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#CrossCustomer: the numbers in CrossRows'', CASE WHEN @v = ''99999'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 99999.''));
    ';
END

IF OBJECT_ID('tempdb..#Answer') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Answer exists', 'NOT RUN', 'There is no table #Answer. Did you paste your code, with INTO #Answer?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('MonthStart'), ('Sales'), ('Change')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#Answer') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Answer columns', 'FAIL', 'The columns must be: MonthStart, Sales, Change.');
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
    VALUES (''#Answer: the dates in MonthStart'', CASE WHEN @v = ''109577'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 109577.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Sales] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the numbers in Sales'', CASE WHEN @v = ''12503251.53'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 12503251.53.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Change] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the numbers in Change'', CASE WHEN @v = ''-458148.73'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need -458148.73.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Sales] AS DECIMAL(18, 2)) * CAST([Change] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: Sales and Change in the same rows'', CASE WHEN @v = ''-470803492660.73'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need -470803492660.73.''));
    ';
END

SELECT CheckName, Status, Detail FROM #Report ORDER BY Step;

SELECT CASE WHEN EXISTS (SELECT 1 FROM #Report WHERE Status <> 'PASS') THEN 'NOT PASSED' ELSE 'LESSON PASSED' END AS Result;
