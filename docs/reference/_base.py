import pandas as pd
from pathlib import Path

CSV = """OrderID,OrderDate,Customer,Region,Product,Qty,UnitPrice
1001,2026-01-05, acme ltd ,North,Laptop,2,800
1002,2026-01-09,Birch Ltd,South,Mouse,10,15
1003,2026-02-14,Cobalt Ltd,North,Monitor,3,200
1004,2026-02-20,Birch Ltd,East,Laptop,1,800
1005,2026-03-02,Delta Ltd,South,Keyboard,5,40
1006,2026-03-02,Delta Ltd,South,Keyboard,5,40
"""
Path("sales_practice.csv").write_text(CSV, encoding="utf-8")
df = pd.read_csv("sales_practice.csv", parse_dates=["OrderDate"])

# clean = no stray spaces, no repeated order, with Revenue (5 rows)
clean = df.assign(Customer=df["Customer"].str.strip().str.title())
clean = clean.drop_duplicates(subset=["OrderDate", "Customer", "Product", "Qty"])
clean = clean.assign(Revenue=clean["Qty"] * clean["UnitPrice"]).reset_index(drop=True)

customers = pd.DataFrame({
    "Customer": ["Acme Ltd", "Birch Ltd", "Cobalt Ltd", "Delta Ltd", "Elm Ltd"],
    "Segment":  ["SME", "Corporate", "SME", "Public", "SME"],
    "Phone":    ["0113-496-0001", "0113-496-0002", "0113-496-0003", "0113-496-0004", "0113-496-0005"],
    "Email":    ["buy@acme.example", "ap@birch.example", "po@cobalt.example", "it@delta.example", "hi@elm.example"],
})
