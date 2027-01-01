# pandas: load and inspect
lessons: 017
A DataFrame is a table in memory. Inspect the data before you change it.

```python setup base
```

### read_csv with dates and types
Use: Set types when you load. This stops wrong types.
```python
typed = pd.read_csv("sales_practice.csv", parse_dates=["OrderDate"],
                    dtype={"OrderID": "int64", "Region": "category"})
print(typed.dtypes)
```

### UK dates
Use: Read 05/01/2026 as 5 January.
```python
import io
text = "OrderID,OrderDate\n1,05/01/2026\n"
uk = pd.read_csv(io.StringIO(text), parse_dates=["OrderDate"], date_format="%d/%m/%Y")
print(uk["OrderDate"].iloc[0].strftime("%d %B %Y"))
```
Trap: without date_format or dayfirst=True, pandas reads it as 1 May.

### Excel, Parquet and JSON
Use: Load other formats. Excel needs openpyxl. Parquet needs pyarrow.
```python
df.to_excel("sales.xlsx", sheet_name="Sales", index=False)
df.to_parquet("sales.parquet", index=False)
df.head(2).to_json("orders.json", orient="records", date_format="iso")
print(pd.read_excel("sales.xlsx", sheet_name="Sales").shape)
print(pd.read_parquet("sales.parquet").shape)
print(pd.read_json("orders.json").shape)
```

### head, shape, info
Use: First look at a table.
```python
print(df.head(3))
print(df.shape)
df.info(memory_usage=False)
```

### describe and value_counts
Use: Summary of number columns. Count of each value.
```python
print(df[["Qty", "UnitPrice"]].describe().round(1))
print(df["Region"].value_counts())
```

### Missing, distinct and repeated rows
Use: Check quality before you trust a total.
```python
print(df.isna().sum().sum())
print(df["Customer"].nunique())
business_key = ["OrderDate", "Customer", "Product", "Qty"]
print(df.duplicated(subset=business_key).sum())
```

### Check a column type
Use: In pandas 3, text columns have type str, not object.
```python
print(df["Customer"].dtype, df["Qty"].dtype)
print(pd.api.types.is_numeric_dtype(df["Qty"]), pd.api.types.is_numeric_dtype(df["Customer"]))
```

### Save the result
Use: Save a clean table.
```python
clean.to_csv("clean.csv", index=False)
print(len(pd.read_csv("clean.csv")))
```
