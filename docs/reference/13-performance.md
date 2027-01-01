# Performance and scale
lessons: none yet
Measure before and after. pandas holds all data in memory.
Rule of thumb, not a limit: under about 1 GB use pandas. Larger on one machine, try DuckDB or Polars. Larger still, consider Spark.

```python setup base
```

### Work on whole columns
Use: Much faster than a loop or apply.
```python
df["Revenue"] = df["Qty"] * df["UnitPrice"]
print(df["Revenue"].sum())
```

### Use less memory
Use: Category for few distinct values. Smaller number types.
```python
print(df["Region"].astype("category").dtype.name)
print(pd.to_numeric(df["Qty"], downcast="integer").dtype)
```

### Read less, read in parts, read faster
Use: Load only the columns you need. Process a big file in chunks. Try the pyarrow engine.
```python
print(pd.read_csv("sales_practice.csv", usecols=["OrderID", "Qty"]).shape)
print(sum(len(chunk) for chunk in pd.read_csv("sales_practice.csv", chunksize=4)))
print(pd.read_csv("sales_practice.csv", engine="pyarrow", dtype_backend="pyarrow")["Qty"].dtype)
```

### Parquet with partitions
Use: Compressed, typed files. One folder per region.
```python
from pathlib import Path
df.to_parquet("lake", partition_cols=["Region"])
print(sorted(p.name for p in Path("lake").iterdir()))
```

### DuckDB on files
Use: SQL on files with no database server.
```python
import duckdb
from pathlib import Path
Path("sales").mkdir(exist_ok=True)
df.to_parquet("sales/part1.parquet", index=False)
print(duckdb.sql("SELECT Region, SUM(Qty*UnitPrice) AS Revenue "
                 "FROM 'sales/*.parquet' GROUP BY Region ORDER BY Region").df())
```

### Polars
Use: A fast DataFrame library that uses all CPU cores.
```python
import polars as pl
df.to_parquet("s.parquet", index=False)
print(pl.scan_parquet("s.parquet").group_by("Region").agg(pl.col("Qty").sum()).sort("Region").collect())
```

### PySpark
Use: Data too large for one machine. Needs Java. [HOME] only.
```python
from pyspark.sql import SparkSession
spark = SparkSession.builder.master("local[1]").config("spark.ui.enabled", "false").getOrCreate()
df.to_parquet("s.parquet", index=False, coerce_timestamps="us")
spark.read.parquet("s.parquet").groupBy("Region").sum("Qty").orderBy("Region").show()
spark.stop()
```

### Time a line
Use: In Jupyter, write %timeit before a line. In a script, use timeit.
```python volatile
import timeit
print(timeit.timeit(lambda: df.groupby("Region")["Qty"].sum(), number=100), "seconds for 100 runs")
```
