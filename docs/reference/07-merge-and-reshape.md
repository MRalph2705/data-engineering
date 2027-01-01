# pandas: merge, concat, reshape
lessons: 017
merge is JOIN. concat is UNION ALL. Check the row count after each merge.

```python setup base
```

### Inner and left join
Use: Add the segment to each order.
```python
out = clean.merge(customers[["Customer", "Segment"]], on="Customer", how="left")
print(len(out), out["Segment"].tolist())
print(len(clean.merge(customers, on="Customer", how="inner")))
```
Trap: pandas matches an empty key to an empty key. SQL does not. Drop or fill empty keys first.

### Different key names
Use: Join when the columns have different names.
```python
other = customers.rename(columns={"Customer": "CustName"})
print(len(clean.merge(other, left_on="Customer", right_on="CustName")))
```

### validate
Use: Stop when the lookup table has duplicate keys. This stops row multiplication.
```python
doubled = pd.concat([customers, customers.head(1)])
try:
    clean.merge(doubled, on="Customer", how="left", validate="many_to_one")
except pd.errors.MergeError as error:
    print("MergeError:", str(error).splitlines()[0])
```

### Anti-join
Use: Find customers with no orders.
```python
m = customers.merge(clean[["Customer"]], on="Customer", how="left", indicator=True)
print(m[m["_merge"] == "left_only"]["Customer"].tolist())
```

### Stack rows or columns
Use: Add two years together.
```python
print(len(pd.concat([clean, clean], ignore_index=True)))
print(pd.concat([clean["OrderID"], clean["Revenue"]], axis=1).shape)
```

### Unpivot and pivot
Use: Month columns into rows, and back.
```python
wide = pd.DataFrame({"Region": ["North", "South"], "Jan": [10, 20], "Feb": [30, 40]})
long = wide.melt(id_vars="Region", var_name="Month", value_name="Revenue")
print(long)
print(long.pivot(index="Region", columns="Month", values="Revenue"))
```

### Explode a list in one cell
Use: Change "a,b,c" in one row into three rows.
```python
tags = pd.DataFrame({"id": [1], "Tags": ["a,b,c"]})
print(tags.assign(Tag=tags["Tags"].str.split(",")).explode("Tag")[["id", "Tag"]])
```

### Flatten nested JSON
Use: API data into a table.
```python
records = [{"order_id": 1, "items": [{"sku": "A", "qty": 2}, {"sku": "B", "qty": 1}]}]
print(pd.json_normalize(records, record_path="items", meta=["order_id"]))
```
