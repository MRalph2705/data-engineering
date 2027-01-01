# Python and SQL Server
lessons: 064 [HOME]
Use SQLAlchemy with pandas. Use pyodbc for bulk inserts and procedures. The ODBC Driver for SQL Server needs admin rights to install.
[HOME] Creating, loading or truncating permanent tables belongs on your own SQL Server, never a work server.
Where a snippet says "stand-in", SQLite takes the place of SQL Server so that you can run it. That proves the Python, not the T-SQL.

```python setup base
from sqlalchemy import create_engine, event, text

engine = create_engine("sqlite://")                    # stand-in for SQL Server

@event.listens_for(engine, "connect")
def add_schema(connection, record):
    connection.execute("ATTACH ':memory:' AS stg")

clean.to_sql("Sales", engine, schema="stg", index=False)
```

### Create an engine for SQL Server
Use: Windows authentication. This line makes no connection yet. Change MYSERVER and SalesDW.
```python norun: needs pyodbc and the ODBC driver for SQL Server
url = ("mssql+pyodbc://@MYSERVER/SalesDW?driver=ODBC+Driver+18+for+SQL+Server"
       "&trusted_connection=yes")
mssql = create_engine(url, fast_executemany=True)
```
Trap: Driver 18 checks the server certificate. TrustServerCertificate=yes turns that check off. Use it on a home lab only.

### Read a query
Use: SQL result into a DataFrame. Stand-in.
```python
print(pd.read_sql("SELECT Region, Revenue FROM stg.Sales WHERE Region = 'North'", engine))
```

### Parameters
Use: Pass values safely. This stops SQL injection. Stand-in.
```python
query = text("SELECT OrderID FROM stg.Sales WHERE Revenue >= :minimum ORDER BY OrderID")
print(pd.read_sql(query, engine, params={"minimum": 600})["OrderID"].tolist())
```

### Read in chunks
Use: A large table with little memory. Stand-in.
```python
for chunk in pd.read_sql("SELECT * FROM stg.Sales", engine, chunksize=2):
    print(len(chunk))
```

### Reload a staging table in one transaction
Use: Empty and load together. If one step fails, both are undone. Stand-in.
```python
with engine.begin() as conn:
    conn.execute(text("DELETE FROM stg.Sales"))
    clean.to_sql("Sales", conn, schema="stg", if_exists="append", index=False)
print(pd.read_sql("SELECT COUNT(*) AS n FROM stg.Sales", engine)["n"].iloc[0], "rows")
```

### Call a stored procedure
Use: Move data from staging to the target with T-SQL. Needs SQL Server and the procedure.
```python norun: needs SQL Server with the procedure etl.usp_LoadSales
with mssql.begin() as conn:
    conn.execute(text("EXEC etl.usp_LoadSales @LoadDate = :d"), {"d": "2026-03-02"})
```

### [WORK] Load rows into a temporary table
Use: No admin rights and no permanent table. The temp table lives while the connection is open.
```python norun: needs SQL Server
import pyodbc

connection = pyodbc.connect("DRIVER={ODBC Driver 18 for SQL Server};SERVER=MYSERVER;"
                            "DATABASE=SalesDW;Trusted_Connection=yes")
cursor = connection.cursor()
cursor.execute("CREATE TABLE #Sales (OrderID int, Qty int)")
cursor.fast_executemany = True
cursor.executemany("INSERT INTO #Sales VALUES (?, ?)", [(1001, 2), (1002, 10)])
print(cursor.execute("SELECT SUM(Qty) FROM #Sales").fetchval())
connection.close()
```

Caution: never put a password in code. Read the connection string from an environment variable. Add .env to .gitignore.
