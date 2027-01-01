# pandas: select, filter, sort, new columns
lessons: 017
Use `.loc` for conditions and `.iloc` for positions. Put each condition in brackets. Use `&`, `|` and `~`, not and, or, not.

```python setup base
```

### Select columns
Use: Keep only what you need.
```python
print(df[["OrderID", "Qty"]].head(2))
```

### Filter rows
Use: Like WHERE.
```python
print(df[df["Region"] == "North"]["OrderID"].tolist())
print(df[(df["Region"] == "North") & (df["Qty"] > 2)]["OrderID"].tolist())
```

### isin, contains, query
Use: Like IN and LIKE.
```python
print(df[df["Product"].isin(["Laptop", "Monitor"])]["OrderID"].tolist())
print(df[df["Product"].str.contains("board", case=False)]["OrderID"].tolist())
print(df.query("Region == 'South' and Qty >= 5")["OrderID"].tolist())
```

### A date range
Use: All of February, also when times exist.
```python
feb = df[(df["OrderDate"] >= "2026-02-01") & (df["OrderDate"] < "2026-03-01")]
print(feb["OrderID"].tolist())
```
Trap: between("2026-02-01", "2026-02-28") stops at 00:00 on the last day.

### Set values on matching rows
Use: Change only some rows.
```python
out = df.copy()
out.loc[out["Qty"] > 5, "Flag"] = "Bulk"
print(out["Flag"].fillna("-").tolist())
```
Trap: out[out["Qty"] > 5]["Flag"] = "Bulk" changes a copy. In pandas 3 it never changes out.

### iloc
Use: First 3 rows and first 2 columns.
```python
print(df.iloc[0:3, 0:2])
```

### New column
Use: Add revenue. The total includes the repeated order.
```python
out = df.assign(Revenue=lambda d: d["Qty"] * d["UnitPrice"])
print(out["Revenue"].sum())
```

### IF and CASE WHEN
Use: np.where is one condition. np.select is many.
```python
import numpy as np
print(np.where(clean["Revenue"] >= 500, "Large", "Small").tolist())
print(np.select([clean["Revenue"] >= 1000, clean["Revenue"] >= 200], ["A", "B"], default="C").tolist())
```

### Sort and top n
Use: Like ORDER BY and TOP (3).
```python
print(clean.sort_values(["Region", "Revenue"], ascending=[True, False])[["Region", "Revenue"]])
print(clean.nlargest(3, "Revenue")["OrderID"].tolist())
```
