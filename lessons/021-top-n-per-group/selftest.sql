-- selftest.sql for lesson 021 (SQL Server 2017, temporary tables only, no admin rights)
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

DROP TABLE IF EXISTS #TopRN;
DROP TABLE IF EXISTS #TopApply;
DROP TABLE IF EXISTS #SameCheck;
DROP TABLE IF EXISTS #TopTies;
DROP TABLE IF EXISTS #Answer;

-- PASTE START


-- PASTE END

DROP TABLE IF EXISTS #Report;
CREATE TABLE #Report (Step INT IDENTITY(1, 1), CheckName VARCHAR(100), Status VARCHAR(7), Detail VARCHAR(250));

IF OBJECT_ID('tempdb..#TopRN') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#TopRN exists', 'NOT RUN', 'There is no table #TopRN. Did you paste your code, with INTO #TopRN?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('CustomerID'), ('OrderID'), ('Amount'), ('RowNo')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#TopRN') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#TopRN columns', 'FAIL', 'The columns must be: CustomerID, OrderID, Amount, RowNo.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #TopRN;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopRN: the number of rows'', CASE WHEN @v = ''6000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 6000.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([CustomerID] AS BIGINT))) FROM #TopRN;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopRN: the numbers in CustomerID'', CASE WHEN @v = ''6003000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 6003000.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([OrderID] AS BIGINT))) FROM #TopRN;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopRN: the numbers in OrderID'', CASE WHEN @v = ''253731000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 253731000.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Amount] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #TopRN;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopRN: the numbers in Amount'', CASE WHEN @v = ''2929970.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 2929970.00.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([RowNo] AS BIGINT))) FROM #TopRN;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopRN: the numbers in RowNo'', CASE WHEN @v = ''12000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 12000.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([CustomerID] AS DECIMAL(18, 2)) * CAST([RowNo] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #TopRN;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopRN: CustomerID and RowNo in the same rows'', CASE WHEN @v = ''12006000.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 12006000.00.''));
    ';
END

IF OBJECT_ID('tempdb..#TopApply') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#TopApply exists', 'NOT RUN', 'There is no table #TopApply. Did you paste your code, with INTO #TopApply?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('CustomerID'), ('OrderID'), ('Amount')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#TopApply') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#TopApply columns', 'FAIL', 'The columns must be: CustomerID, OrderID, Amount.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #TopApply;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopApply: the number of rows'', CASE WHEN @v = ''6000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 6000.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([CustomerID] AS BIGINT))) FROM #TopApply;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopApply: the numbers in CustomerID'', CASE WHEN @v = ''6003000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 6003000.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([OrderID] AS BIGINT))) FROM #TopApply;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopApply: the numbers in OrderID'', CASE WHEN @v = ''253731000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 253731000.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Amount] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #TopApply;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopApply: the numbers in Amount'', CASE WHEN @v = ''2929970.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 2929970.00.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([CustomerID] AS DECIMAL(18, 2)) * CAST([Amount] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #TopApply;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopApply: CustomerID and Amount in the same rows'', CASE WHEN @v = ''2931551520.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 2931551520.00.''));
    ';
END

IF OBJECT_ID('tempdb..#SameCheck') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#SameCheck exists', 'NOT RUN', 'There is no table #SameCheck. Did you paste your code, with INTO #SameCheck?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('DiffRows')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#SameCheck') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#SameCheck columns', 'FAIL', 'The columns must be: DiffRows.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #SameCheck;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#SameCheck: the number of rows'', CASE WHEN @v = ''1'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 1.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([DiffRows] AS BIGINT))) FROM #SameCheck;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#SameCheck: the numbers in DiffRows'', CASE WHEN @v = ''0'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 0.''));
    ';
END

IF OBJECT_ID('tempdb..#TopTies') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#TopTies exists', 'NOT RUN', 'There is no table #TopTies. Did you paste your code, with INTO #TopTies?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('CustomerID'), ('OrderID'), ('Amount'), ('RankNo')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#TopTies') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#TopTies columns', 'FAIL', 'The columns must be: CustomerID, OrderID, Amount, RankNo.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #TopTies;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopTies: the number of rows'', CASE WHEN @v = ''8000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 8000.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([CustomerID] AS BIGINT))) FROM #TopTies;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopTies: the numbers in CustomerID'', CASE WHEN @v = ''8004000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 8004000.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([OrderID] AS BIGINT))) FROM #TopTies;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopTies: the numbers in OrderID'', CASE WHEN @v = ''404908000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 404908000.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Amount] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #TopTies;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopTies: the numbers in Amount'', CASE WHEN @v = ''3879960.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 3879960.00.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([RankNo] AS BIGINT))) FROM #TopTies;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopTies: the numbers in RankNo'', CASE WHEN @v = ''16000'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 16000.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([CustomerID] AS DECIMAL(18, 2)) * CAST([RankNo] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #TopTies;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#TopTies: CustomerID and RankNo in the same rows'', CASE WHEN @v = ''16008000.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 16008000.00.''));
    ';
END

IF OBJECT_ID('tempdb..#Answer') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Answer exists', 'NOT RUN', 'There is no table #Answer. Did you paste your code, with INTO #Answer?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('Country'), ('OrderID'), ('Amount')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#Answer') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Answer columns', 'FAIL', 'The columns must be: Country, OrderID, Amount.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the number of rows'', CASE WHEN @v = ''10'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 10.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(LEN([Country]) AS BIGINT)) * 1000 + COUNT(DISTINCT [Country])) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the text in Country'', CASE WHEN @v = ''50005'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 50005.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([OrderID] AS BIGINT))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the numbers in OrderID'', CASE WHEN @v = ''460810'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 460810.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([Amount] AS DECIMAL(18, 2))) AS DECIMAL(18, 2))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the numbers in Amount'', CASE WHEN @v = ''5049.70'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 5049.70.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([OrderID] AS DECIMAL(18, 2)) * CAST([Amount] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: OrderID and Amount in the same rows'', CASE WHEN @v = ''232694820.30'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 232694820.30.''));
    ';
END

SELECT CheckName, Status, Detail FROM #Report ORDER BY Step;

SELECT CASE WHEN EXISTS (SELECT 1 FROM #Report WHERE Status <> 'PASS') THEN 'NOT PASSED' ELSE 'LESSON PASSED' END AS Result;
