# Dimensional modelling
lessons: 027, 028, 029
A star schema has a fact table in the centre and dimensions around it.

### Terms
Use: The words and the rule for each.
```text
Fact table          events and numbers; many rows
Dimension           words that describe the event; one row per thing
Surrogate key       your own number; a source key can change
Unknown member      key -1; facts with no match point here, so none are lost
Additive measure    revenue: you can sum it across all dimensions
Not additive        percentage, distinct count: calculate again at each level
Date dimension      one row per day, with month, weekday, bank holiday
SCD type 1          overwrite; history is not needed
SCD type 2          add a row with dates; reports need the value at that time
Fan-out             1 order joins 3 notes and repeats the amount; aggregate first
```

### Example: fact table with an unknown member
Use: Keep every order, even with no matching customer.
```python setup base
```
```python
known = customers[customers["Customer"].isin(["Birch Ltd", "Cobalt Ltd"])][["Customer", "Segment"]]
dim = known.sort_values("Customer").reset_index(drop=True)
dim.insert(0, "customer_key", dim.index + 1)
unknown = pd.DataFrame({"customer_key": [-1], "Customer": ["Unknown"], "Segment": ["Unknown"]})
dim = pd.concat([unknown, dim], ignore_index=True)

fact = clean.merge(dim[["customer_key", "Customer"]], on="Customer", how="left",
                   validate="many_to_one")
fact["customer_key"] = fact["customer_key"].fillna(-1).astype(int)
if len(fact) != len(clean):
    raise ValueError("the join changed the row count")
print(fact["customer_key"].tolist())
```
