-- [WORK] SQL Server 2017 or later. Temporary table only. Run all of this file as one batch in SSMS.
-- It changes the language of this session and sets us_english at the end.
-- It checks the claims on the "MSSQL: traps to check" reference page. Each line says PASS or FAIL.
SET NOCOUNT ON;
DROP TABLE IF EXISTS #Visits;
CREATE TABLE #Visits (VisitID int, Site varchar(10), ArrivedAt datetime2, Minutes int);
INSERT INTO #Visits VALUES
 (1,'North','2026-01-01 09:00',30), (2,'North','2026-01-01 10:00',90),
 (3,'North','2026-01-02 11:00',90), (4,'South','2026-01-02 12:00',NULL),
 (5,'South','2026-01-03 13:00',200);

SELECT 'int AVG is whole' AS Claim,
       CASE WHEN (SELECT AVG(Minutes) FROM #Visits WHERE Site = 'North') = 70 THEN 'PASS' ELSE 'FAIL' END AS Result
UNION ALL
SELECT 'HAVING keeps 2 sites',
       CASE WHEN (SELECT COUNT(*) FROM (SELECT Site FROM #Visits WHERE Minutes > 0 GROUP BY Site HAVING AVG(Minutes) > 60) x) = 2 THEN 'PASS' ELSE 'FAIL' END
UNION ALL
SELECT 'NULL counts',
       CASE WHEN (SELECT COUNT(*) - COUNT(Minutes) FROM #Visits) = 1
             AND NOT EXISTS (SELECT 1 FROM #Visits WHERE Minutes = NULL) THEN 'PASS' ELSE 'FAIL' END
UNION ALL
SELECT 'RANK leaves a gap, DENSE_RANK does not',
       CASE WHEN EXISTS (SELECT 1 FROM (SELECT Minutes, RANK() OVER (ORDER BY Minutes DESC) r,
                          DENSE_RANK() OVER (ORDER BY Minutes DESC) d FROM #Visits WHERE Minutes IS NOT NULL) x
                          WHERE Minutes = 30 AND r = 4 AND d = 3) THEN 'PASS' ELSE 'FAIL' END
UNION ALL
SELECT 'latest visit per site is 3 and 5',
       CASE WHEN (SELECT SUM(VisitID) FROM (SELECT VisitID, ROW_NUMBER() OVER (PARTITION BY Site ORDER BY ArrivedAt DESC, VisitID DESC) n FROM #Visits) x WHERE n = 1) = 8 THEN 'PASS' ELSE 'FAIL' END
UNION ALL
SELECT 'default LAST_VALUE frame stops at current row',
       CASE WHEN EXISTS (SELECT 1 FROM (SELECT VisitID, LAST_VALUE(VisitID) OVER (PARTITION BY Site ORDER BY ArrivedAt) v FROM #Visits) x WHERE VisitID = 1 AND v = 1) THEN 'PASS' ELSE 'FAIL' END
UNION ALL
SELECT 'median of North is 90',
       CASE WHEN (SELECT DISTINCT PERCENTILE_DISC(0.5) WITHIN GROUP (ORDER BY Minutes) OVER (PARTITION BY Site) FROM #Visits WHERE Site = 'North') = 90 THEN 'PASS' ELSE 'FAIL' END
UNION ALL
SELECT 'two visits on 2 January',
       CASE WHEN (SELECT COUNT(*) FROM #Visits WHERE ArrivedAt >= '2026-01-02' AND ArrivedAt < '2026-01-03') = 2 THEN 'PASS' ELSE 'FAIL' END;

SET LANGUAGE British;
SELECT 'British datetime reads 2026-01-02 as 1 February' AS Claim,
       CASE WHEN MONTH(CAST('2026-01-02' AS datetime)) = 2 AND MONTH(CAST('2026-01-02' AS datetime2)) = 1
            THEN 'PASS' ELSE 'FAIL' END AS Result;
SET LANGUAGE us_english;

DROP TABLE #Visits;
