# pandas: group, pivot and window
lessons: 017, 018, 019, 020, 021
groupby is GROUP BY. transform, rank and shift act like window functions. These use the 5 clean rows.

```python setup base
```

### Group and sum
Use: Revenue per region.
```python
print(clean.groupby("Region")["Revenue"].sum())
```
Trap: groupby drops rows with an empty group value. Use dropna=False to keep them.

### Named aggregations
Use: Several totals with clear names.
```python
print(clean.groupby("Region").agg(
    Orders=("OrderID", "count"), Revenue=("Revenue", "sum"),
    AvgQty=("Qty", "mean"), Customers=("Customer", "nunique")))
```

### Group by month
Use: Revenue per month.
```python
print(clean.groupby(clean["OrderDate"].dt.to_period("M"))["Revenue"].sum())
```

### Filter groups (HAVING)
Use: Keep customers with more than one order.
```python
print(clean.groupby("Customer").filter(lambda g: len(g) > 1)["OrderID"].tolist())
```

### Pivot and crosstab
Use: An Excel-style pivot table.
```python
print(clean.pivot_table(index="Product", columns="Region", values="Revenue",
                        aggfunc="sum", fill_value=0))
print(pd.crosstab(clean["Region"], clean["Product"]))
```

### Share of group (transform)
Use: Each order's share of its region. All rows stay.
```python
share = clean["Revenue"] / clean.groupby("Region")["Revenue"].transform("sum")
print(share.round(2).tolist())
```

### Running total and rank
Use: Like SUM() OVER (ORDER BY) and DENSE_RANK().
```python
print(clean.sort_values(["OrderDate", "OrderID"])["Revenue"].cumsum().tolist())
print(clean["Revenue"].rank(method="dense", ascending=False).astype(int).tolist())
```

### Row number per group
Use: Like ROW_NUMBER() OVER (PARTITION BY Customer ORDER BY OrderDate).
```python
ordered = clean.sort_values(["OrderDate", "OrderID"])
ordered["n"] = ordered.groupby("Customer").cumcount() + 1
print(ordered[["Customer", "OrderID", "n"]])
```

### Lag, growth and moving average
Use: Like LAG. Compare each month with the month before.
```python
monthly = clean.groupby(clean["OrderDate"].dt.to_period("M"))["Revenue"].sum().to_frame()
monthly["Prev"] = monthly["Revenue"].shift(1)
monthly["Growth"] = monthly["Revenue"].pct_change().round(2)
monthly["Avg3"] = monthly["Revenue"].rolling(3).mean()
print(monthly)
```

### Example: latest order per customer
Use: The most common window task.
```python
latest = (clean.sort_values(["OrderDate", "OrderID"])
               .groupby("Customer", as_index=False)
               .tail(1))
print(sorted(latest["OrderID"].tolist()))
```
This gives 1005 for Delta Ltd, because clean data has no order 1006. On raw data you get 1006.
