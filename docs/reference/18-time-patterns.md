# Time patterns
lessons: 022, 028
Four patterns solve many reporting questions.

```python setup base
```

### As-of join: what was true when it happened
Use: The list price on the day of each order.
```python
prices = pd.DataFrame({
    "Product": ["Laptop", "Laptop"],
    "valid_from": pd.to_datetime(["2026-01-01", "2026-02-01"]).astype(clean["OrderDate"].dtype),
    "list_price": [820, 790],
})
laptops = clean[clean["Product"] == "Laptop"].sort_values("OrderDate")
priced = pd.merge_asof(laptops, prices.sort_values("valid_from"),
                       left_on="OrderDate", right_on="valid_from", by="Product")
print(priced[["OrderID", "list_price"]])
```

### Date spine: also the days with nothing
Use: Show each day in March.
```python
spine = pd.DataFrame({"OrderDate": pd.date_range("2026-03-01", "2026-03-31")})
daily = clean.groupby("OrderDate", as_index=False).agg(Orders=("OrderID", "count"))
march = spine.merge(daily, on="OrderDate", how="left").fillna({"Orders": 0})
print(len(march), int(march["Orders"].sum()))
```

### Snapshot: what was open on a date
Use: Started on or before the date, and not yet ended.
```python
spells = pd.DataFrame({"id": [1, 2, 3],
                       "start": pd.to_datetime(["2026-01-01", "2026-01-10", "2026-02-01"]),
                       "end": pd.to_datetime(["2026-01-05", None, None])})
on = pd.Timestamp("2026-01-31")
print(spells[(spells["start"] <= on) & (spells["end"].isna() | (spells["end"] > on))]["id"].tolist())
```

### Next event: did it happen again within N days
Use: Days to the next order of the same customer.
```python
s = clean.sort_values(["Customer", "OrderDate", "OrderID"]).copy()
s["next"] = s.groupby("Customer")["OrderDate"].shift(-1)
s["days"] = (s["next"] - s["OrderDate"]).dt.days
print(s[["Customer", "OrderID", "days"]])
```
Trap: recent events have not had time for a next event. Leave them out of a rate, or the rate looks too low.
