# pandas: clean
lessons: 017
Use `.str` for text. Use `pd.to_numeric` for types. Methods return a new object, so assign the result.

```python setup base
```

### Trim and proper case
Use: Change " acme ltd " to "Acme Ltd".
```python
names = df["Customer"].str.strip().str.title()
print(names.iloc[0])
```

### Replace text and extract with a pattern
Use: Remove dashes. Get the email domain.
```python
print(customers["Phone"].str.replace("-", "", regex=False).iloc[0])
print(customers["Email"].str.extract(r"@(.+)$")[0].iloc[0])
```

### Split one column into two
Use: Split at the first space. Trim first, or the first part is empty.
```python
parts = df["Customer"].str.strip().str.split(" ", n=1, expand=True)
parts.columns = ["First", "Rest"]
print(parts.head(2))
```

### Rename columns
Use: Lower-case all names for a database load. Keep the result in a new name.
```python
for_sql = df.rename(columns=str.lower).rename(columns={"qty": "quantity"})
print(list(for_sql.columns))
```
Trap: after you lower-case df itself, df["Qty"] raises KeyError.

### Text to number and date
Use: Bad values become empty, not an error. Like TRY_CONVERT.
```python
print(pd.to_numeric(pd.Series(["2", "ten"]), errors="coerce"))
print(pd.to_datetime(pd.Series(["2026-01-05", "2026-13-01"]), format="%Y-%m-%d", errors="coerce"))
```

### Fill, drop and replace empty values
Use: Like COALESCE. Make all kinds of empty the same first.
```python
s = pd.Series(["SME", "N/A", ""])
s = s.replace({"N/A": pd.NA, "": pd.NA})
print(s.fillna("Unknown").tolist())
print(s.dropna().tolist())
```

### Drop duplicates
Use: Remove the repeated order 1006.
```python
business_key = ["OrderDate", "Customer", "Product", "Qty"]
print(len(df.drop_duplicates(subset=business_key, keep="first")))
```

### Map codes and clip values
Use: Change names to codes. Change negative numbers to 0.
```python
print(df["Region"].map({"North": "N", "South": "S", "East": "E"}).tolist())
print(pd.Series([-2, 5]).clip(lower=0).tolist())
```

### Example: one clean function
Use: One place for the cleaning rules. Then you can test it.
```python
def clean_sales(raw: pd.DataFrame) -> pd.DataFrame:
    return (
        raw
        .assign(
            Customer=lambda d: d["Customer"].str.strip().str.title(),
            Qty=lambda d: pd.to_numeric(d["Qty"], errors="coerce"),
        )
        .dropna(subset=["OrderID", "Qty"])
        .drop_duplicates(subset=["OrderDate", "Customer", "Product", "Qty"])
        .reset_index(drop=True)
    )

result = clean_sales(df)
print(len(result), result.loc[0, "Customer"])
```
