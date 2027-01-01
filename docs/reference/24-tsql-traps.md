# MSSQL: traps to check
lessons: 001, 003, 004, 019, 026
[WORK] SQL Server 2017, temporary tables only. Run the setup block in SSMS first.
The build checks these results on DuckDB through a translation. That is practice only. To prove them on SQL Server, run reference_tsql_selftest.sql in SSMS.

```tsql setup
DROP TABLE IF EXISTS #Visits;
CREATE TABLE #Visits (VisitID int, Site varchar(10), ArrivedAt datetime2, Minutes int);
INSERT INTO #Visits VALUES
 (1,'North','2026-01-01 09:00',30), (2,'North','2026-01-01 10:00',90),
 (3,'North','2026-01-02 11:00',90), (4,'South','2026-01-02 12:00',NULL),
 (5,'South','2026-01-03 13:00',200);
```

### Order of work: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY
Use: WHERE filters rows. HAVING filters groups. Only ORDER BY can use a SELECT alias.
```tsql duck
SELECT Site, AVG(Minutes) AS AvgMinutes
FROM #Visits
WHERE Minutes > 0
GROUP BY Site
HAVING AVG(Minutes) > 60
ORDER BY AvgMinutes DESC;
```
SQL Server gives whole numbers here, 200 and 70, because Minutes is int. Use AVG(Minutes * 1.0) for decimals.

### NULL
Use: Nothing equals NULL, not even NULL. Use IS NULL.
```tsql duck
SELECT COUNT(*) AS AllRows, COUNT(Minutes) AS WithValue,
       SUM(CASE WHEN Minutes = NULL THEN 1 ELSE 0 END) AS EqualsNull,
       SUM(CASE WHEN Minutes IS NULL THEN 1 ELSE 0 END) AS IsNull
FROM #Visits;
```

### RANK, DENSE_RANK, ROW_NUMBER
Use: RANK leaves a gap after a tie. DENSE_RANK does not. ROW_NUMBER has no ties.
```tsql duck
SELECT VisitID, Minutes,
       RANK()       OVER (ORDER BY Minutes DESC) AS Rnk,
       DENSE_RANK() OVER (ORDER BY Minutes DESC) AS DenseRnk,
       ROW_NUMBER() OVER (ORDER BY Minutes DESC, VisitID) AS RowNum
FROM #Visits
WHERE Minutes IS NOT NULL
ORDER BY RowNum;
```

### Filter a window result
Use: WHERE cannot see a window column. Wrap it in a CTE.
```tsql duck
WITH Numbered AS (
    SELECT Site, VisitID,
           ROW_NUMBER() OVER (PARTITION BY Site ORDER BY ArrivedAt DESC, VisitID DESC) AS n
    FROM #Visits
)
SELECT Site, VisitID FROM Numbered WHERE n = 1 ORDER BY Site;
```

### LAST_VALUE needs a full frame
Use: The default frame ends at the current row.
```tsql duck
SELECT VisitID,
       LAST_VALUE(VisitID) OVER (PARTITION BY Site ORDER BY ArrivedAt) AS DefaultFrame,
       LAST_VALUE(VisitID) OVER (PARTITION BY Site ORDER BY ArrivedAt
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS FullFrame
FROM #Visits
ORDER BY VisitID;
```

### Percentile
Use: PERCENTILE_DISC returns a value that exists. SQL Server needs OVER and DISTINCT.
```tsql norun: DuckDB cannot check this T-SQL form; use the selftest
SELECT DISTINCT Site,
       PERCENTILE_DISC(0.5) WITHIN GROUP (ORDER BY Minutes) OVER (PARTITION BY Site) AS Median
FROM #Visits;
```

### Dates with times
Use: Take a whole day with >= and <.
```tsql duck
SELECT COUNT(*) AS OnSecondJan
FROM #Visits
WHERE ArrivedAt >= '2026-01-02' AND ArrivedAt < '2026-01-03';
```

### UK date settings can misread datetime
Use: Use date or datetime2 for new columns. With British language settings, the old datetime type reads '2026-01-02' as 1 February.
```tsql norun: depends on the SQL Server language setting; see the selftest
SET LANGUAGE British;
SELECT MONTH(CAST('2026-01-02' AS datetime))  AS OldType,   -- 2
       MONTH(CAST('2026-01-02' AS datetime2)) AS NewType;   -- 1
```
