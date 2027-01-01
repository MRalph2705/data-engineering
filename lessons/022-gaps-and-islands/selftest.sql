-- selftest.sql for lesson 022 (SQL Server 2017, temporary tables only, no admin rights)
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
DROP TABLE IF EXISTS #Logins;

WITH d(x) AS (SELECT 0 UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9),
n AS (
    SELECT a.x * 10 + b.x AS n
    FROM d AS a CROSS JOIN d AS b
    WHERE a.x * 10 + b.x < 45
),
u(UserID) AS (SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3),
dup(k) AS (SELECT 1 UNION ALL SELECT 2)
SELECT u.UserID, DATEADD(DAY, n.n, CAST('2025-03-01' AS DATE)) AS LoginDate
INTO #Logins
FROM n CROSS JOIN u CROSS JOIN dup
WHERE (n.n * n.n + n.n * u.UserID + u.UserID * 5) % 29 < 19
  AND (dup.k = 1 OR (n.n + u.UserID) % 4 = 0);
-- SETUP-END

DROP TABLE IF EXISTS #LoginDays;
DROP TABLE IF EXISTS #Islands;
DROP TABLE IF EXISTS #Gaps;
DROP TABLE IF EXISTS #BrokenIslands;
DROP TABLE IF EXISTS #Answer;

-- PASTE START


-- PASTE END

DROP TABLE IF EXISTS #Report;
CREATE TABLE #Report (Step INT IDENTITY(1, 1), CheckName VARCHAR(100), Status VARCHAR(7), Detail VARCHAR(250));

IF OBJECT_ID('tempdb..#LoginDays') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#LoginDays exists', 'NOT RUN', 'There is no table #LoginDays. Did you paste your code, with INTO #LoginDays?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('UserID'), ('LoginDate')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#LoginDays') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#LoginDays columns', 'FAIL', 'The columns must be: UserID, LoginDate.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #LoginDays;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#LoginDays: the number of rows'', CASE WHEN @v = ''95'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 95.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([UserID] AS BIGINT))) FROM #LoginDays;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#LoginDays: the numbers in UserID'', CASE WHEN @v = ''180'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 180.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [LoginDate]) AS BIGINT))) FROM #LoginDays;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#LoginDays: the dates in LoginDate'', CASE WHEN @v = ''875220'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 875220.''));
    ';
END

IF OBJECT_ID('tempdb..#Islands') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Islands exists', 'NOT RUN', 'There is no table #Islands. Did you paste your code, with INTO #Islands?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('UserID'), ('StartDate'), ('EndDate'), ('Days')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#Islands') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Islands columns', 'FAIL', 'The columns must be: UserID, StartDate, EndDate, Days.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #Islands;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Islands: the number of rows'', CASE WHEN @v = ''28'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 28.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([UserID] AS BIGINT))) FROM #Islands;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Islands: the numbers in UserID'', CASE WHEN @v = ''57'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 57.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [StartDate]) AS BIGINT))) FROM #Islands;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Islands: the dates in StartDate'', CASE WHEN @v = ''257887'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 257887.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [EndDate]) AS BIGINT))) FROM #Islands;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Islands: the dates in EndDate'', CASE WHEN @v = ''257954'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 257954.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([Days] AS BIGINT))) FROM #Islands;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Islands: the numbers in Days'', CASE WHEN @v = ''95'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 95.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([UserID] AS DECIMAL(18, 2)) * CAST([Days] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #Islands;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Islands: UserID and Days in the same rows'', CASE WHEN @v = ''180.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 180.00.''));
    ';
END

IF OBJECT_ID('tempdb..#Gaps') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Gaps exists', 'NOT RUN', 'There is no table #Gaps. Did you paste your code, with INTO #Gaps?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('UserID'), ('GapStart'), ('GapEnd'), ('MissingDays')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#Gaps') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Gaps columns', 'FAIL', 'The columns must be: UserID, GapStart, GapEnd, MissingDays.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #Gaps;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Gaps: the number of rows'', CASE WHEN @v = ''25'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 25.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([UserID] AS BIGINT))) FROM #Gaps;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Gaps: the numbers in UserID'', CASE WHEN @v = ''51'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 51.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [GapStart]) AS BIGINT))) FROM #Gaps;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Gaps: the dates in GapStart'', CASE WHEN @v = ''230279'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 230279.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [GapEnd]) AS BIGINT))) FROM #Gaps;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Gaps: the dates in GapEnd'', CASE WHEN @v = ''230289'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 230289.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([MissingDays] AS BIGINT))) FROM #Gaps;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Gaps: the numbers in MissingDays'', CASE WHEN @v = ''35'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 35.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([UserID] AS DECIMAL(18, 2)) * CAST([MissingDays] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #Gaps;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Gaps: UserID and MissingDays in the same rows'', CASE WHEN @v = ''75.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 75.00.''));
    ';
END

IF OBJECT_ID('tempdb..#BrokenIslands') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#BrokenIslands exists', 'NOT RUN', 'There is no table #BrokenIslands. Did you paste your code, with INTO #BrokenIslands?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('BrokenCount')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#BrokenIslands') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#BrokenIslands columns', 'FAIL', 'The columns must be: BrokenCount.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #BrokenIslands;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#BrokenIslands: the number of rows'', CASE WHEN @v = ''1'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 1.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([BrokenCount] AS BIGINT))) FROM #BrokenIslands;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#BrokenIslands: the numbers in BrokenCount'', CASE WHEN @v = ''21'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 21.''));
    ';
END

IF OBJECT_ID('tempdb..#Answer') IS NULL
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Answer exists', 'NOT RUN', 'There is no table #Answer. Did you paste your code, with INTO #Answer?');
END
ELSE IF EXISTS (SELECT 1 FROM (VALUES ('UserID'), ('StartDate'), ('Days')) AS w(Name)
                WHERE NOT EXISTS (SELECT 1 FROM tempdb.sys.columns AS c
                                  WHERE c.object_id = OBJECT_ID('tempdb..#Answer') AND c.name = w.Name COLLATE DATABASE_DEFAULT))
BEGIN
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES ('#Answer columns', 'FAIL', 'The columns must be: UserID, StartDate, Days.');
END
ELSE
BEGIN
    EXEC sp_executesql N'
    DECLARE @v VARCHAR(60);
    SELECT @v = CONVERT(VARCHAR(60), COUNT(*)) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the number of rows'', CASE WHEN @v = ''3'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 3.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([UserID] AS BIGINT))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the numbers in UserID'', CASE WHEN @v = ''6'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 6.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST(DATEDIFF(DAY, ''20000101'', [StartDate]) AS BIGINT))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the dates in StartDate'', CASE WHEN @v = ''27634'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 27634.''));
    SELECT @v = CONVERT(VARCHAR(60), SUM(CAST([Days] AS BIGINT))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: the numbers in Days'', CASE WHEN @v = ''20'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 20.''));
    SELECT @v = CONVERT(VARCHAR(60), CAST(SUM(CAST([UserID] AS DECIMAL(18, 2)) * CAST([Days] AS DECIMAL(18, 2))) AS DECIMAL(28, 2))) FROM #Answer;
    INSERT INTO #Report (CheckName, Status, Detail)
    VALUES (''#Answer: UserID and Days in the same rows'', CASE WHEN @v = ''36.00'' THEN ''PASS'' ELSE ''FAIL'' END, CONCAT(''You have '', ISNULL(@v, ''nothing''), ''. You need 36.00.''));
    ';
END

SELECT CheckName, Status, Detail FROM #Report ORDER BY Step;

SELECT CASE WHEN EXISTS (SELECT 1 FROM #Report WHERE Status <> 'PASS') THEN 'NOT PASSED' ELSE 'LESSON PASSED' END AS Result;
