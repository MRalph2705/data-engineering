"""SETUP blocks for the data-modelling lessons (027 to 032 and 050).

    python tools/modelkit_blocks.py star      the orders data plus #DimCustomer, #DimDate and #FactOrder
    python tools/modelkit_blocks.py oltp      the orders data plus a normalised OLTP model (3NF) and the same star

The blocks run on SQL Server 2017 (temporary tables only) and in the DuckDB stand-in.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402

END = "-- SETUP-END\n"

STAR = """
DROP TABLE IF EXISTS #DimCustomer;
DROP TABLE IF EXISTS #DimDate;
DROP TABLE IF EXISTS #FactOrder;

SELECT ROW_NUMBER() OVER (ORDER BY Country, CustomerID) AS CustomerKey,
       CustomerID, Country, SignupDate
INTO #DimCustomer
FROM #Customers;

SELECT YEAR(OrderDate) * 10000 + MONTH(OrderDate) * 100 + DAY(OrderDate) AS DateKey,
       OrderDate AS FullDate,
       YEAR(OrderDate) AS CalendarYear,
       MONTH(OrderDate) AS CalendarMonth,
       DAY(OrderDate) AS DayOfMonth
INTO #DimDate
FROM (SELECT DISTINCT OrderDate FROM #Orders) AS d;

SELECT o.OrderID, c.CustomerKey, d.DateKey, o.Status, o.Amount
INTO #FactOrder
FROM #Orders AS o
JOIN #DimCustomer AS c ON c.CustomerID = o.CustomerID
JOIN #DimDate AS d ON d.FullDate = o.OrderDate;
"""

# Normalised (3NF) production model. Country, Status and Product text live in small tables.
OLTP = """
DROP TABLE IF EXISTS #Country;
DROP TABLE IF EXISTS #OrderStatus;
DROP TABLE IF EXISTS #Cust;
DROP TABLE IF EXISTS #Ord;

SELECT ROW_NUMBER() OVER (ORDER BY Country) AS CountryID, Country AS CountryName
INTO #Country
FROM (SELECT DISTINCT Country FROM #Customers) AS c;

SELECT ROW_NUMBER() OVER (ORDER BY Status) AS StatusID, Status AS StatusName
INTO #OrderStatus
FROM (SELECT DISTINCT Status FROM #Orders) AS s;

SELECT c.CustomerID, k.CountryID, c.SignupDate
INTO #Cust
FROM #Customers AS c
JOIN #Country AS k ON k.CountryName = c.Country;

SELECT o.OrderID, o.CustomerID, o.OrderDate, s.StatusID, o.Amount
INTO #Ord
FROM #Orders AS o
JOIN #OrderStatus AS s ON s.StatusName = o.Status;
"""


def block(kind):
    text = datasets.ORDERS
    assert text.endswith(END)
    extra = {"star": STAR, "oltp": OLTP + STAR}[kind]
    return text[: -len(END)] + extra + END


if __name__ == "__main__":
    print(block(sys.argv[1] if len(sys.argv) > 1 else "star"))
