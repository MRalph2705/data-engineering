# Analytical SQL in DuckDB
lessons: 018, 019, 020, 021
This is DuckDB SQL, not T-SQL. It runs on a DataFrame, a CSV or a Parquet file.

```python setup base
import duckdb
```

### Query a DataFrame
Use: Move between SQL and pandas.
```python
print(duckdb.sql("SELECT Region, COUNT(*) AS n FROM df GROUP BY Region ORDER BY Region").df())
```

### CTE, CASE and conditional count
Use: Name each step. Count many things in one pass.
```python
print(duckdb.sql("""
    WITH sized AS (
        SELECT Region, CASE WHEN Qty >= 5 THEN 'Bulk' ELSE 'Small' END AS size FROM df
    )
    SELECT COUNT(*) FILTER (WHERE size = 'Bulk') AS bulk,
           COUNT(*) FILTER (WHERE Region = 'North') AS north
    FROM sized
""").df())
```
T-SQL has no FILTER. Use SUM(CASE WHEN ... THEN 1 ELSE 0 END).

### QUALIFY: latest order per customer
Use: Filter on a window result. T-SQL needs a CTE.
```python
print(duckdb.sql("""
    SELECT trim(Customer) AS Customer, OrderID
    FROM df
    QUALIFY row_number() OVER (PARTITION BY trim(Customer) ORDER BY OrderDate DESC, OrderID DESC) = 1
    ORDER BY OrderID
""").df())
```
Always end the window ORDER BY with a unique column. Without it, equal dates can change order between runs.

### LAG and running total
Use: The date before. A total that grows row by row.
```python
print(duckdb.sql("""
    SELECT OrderID,
           lag(OrderDate) OVER (PARTITION BY Customer ORDER BY OrderDate, OrderID) AS before,
           sum(Qty * UnitPrice) OVER (ORDER BY OrderDate, OrderID) AS running
    FROM df ORDER BY OrderID
""").df())
```

### Safe divide and EXCEPT
Use: NULL, not an error, on divide by 0. Prove that a change did not alter a result.
```python
print(duckdb.sql("SELECT 10 / nullif(0, 0) AS safe").fetchall())
print(duckdb.sql("SELECT OrderID FROM df EXCEPT SELECT OrderID FROM clean").fetchall())
```
EXCEPT works one way and ignores repeats. Check both directions and the row counts.
