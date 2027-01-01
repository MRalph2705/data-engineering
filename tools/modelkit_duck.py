"""A DuckDB connection with the orders data, for the Python lessons of the data-modelling part.

    import modelkit_duck
    con = modelkit_duck.orders_connection()     # tables Customers (2000 rows) and Orders (100000 rows)

The SQL comes from tools/datasets.py (the same SETUP block as the SQL lessons). The temporary tables
#Customers and #Orders become the plain tables Customers and Orders.
"""
import re
import sys
from pathlib import Path

import duckdb
import sqlglot

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402


def orders_connection():
    text = re.sub(r"--[^\n]*", "", datasets.ORDERS)
    con = duckdb.connect()
    for statement in sqlglot.transpile(text, read="tsql", write="duckdb"):
        con.execute(statement)
    return con
