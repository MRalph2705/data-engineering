# Core Python
lessons: 009, 010, 011, 012, 013
Learn these before pandas. Pipelines use them for settings, file lists and control flow.

### Variables and types
Use: Store values. Type hints help your editor find errors. Python does not enforce them.
```python
qty: int = 5
price: float = 40.0
name: str = "Delta"
print(type(qty).__name__, type(price).__name__, type(name).__name__)
```

### f-string
Use: Put values inside text, for example in a log message.
```python
rows, secs = 1234567, 0.3456
print(f"Loaded {rows:,} rows in {secs:.1f}s")
```

### List, set, tuple, dictionary
Use: List keeps order. Set removes repeats. Tuple is a fixed group. Dictionary looks a value up by key.
```python
regions = ["North", "South", "East"]
prices = {"Laptop": 800, "Mouse": 15}
unique = set(["Birch", "Birch", "Cobalt"])
key = ("North", 2026)
print(regions[0], prices["Mouse"], sorted(unique), key)
```

### Loop with enumerate
Use: Get a counter and the value together.
```python
for i, region in enumerate(["North", "South"], start=1):
    print(i, region)
```

### zip
Use: Pair two lists, for example into a dictionary.
```python
print(dict(zip(["a", "b"], [1, 2])))
```

### Comprehensions
Use: Make a new list or dictionary in one line.
```python
print([q * 2 for q in [1, 2, 3] if q > 1])
prices = {"Laptop": 800, "Mouse": 15}
print({product: round(value * 1.2, 2) for product, value in prices.items()})
```

### Function with a default and **kwargs
Use: Put repeated logic in one place. A default is the value used when the caller gives none.
```python
def revenue(qty, price=800):
    return qty * price

def log(message, **context):
    print(message, context)

print(revenue(2), revenue(10, 15))
log("load finished", rows=5, table="stg.Sales")
```
Trap: do not use a list as a default value. Python makes it once and shares it between calls. Use None.

### sorted with lambda
Use: Sort a list of dictionaries by one field.
```python
rows = [{"id": 1, "qty": 2}, {"id": 2, "qty": 10}]
print(sorted(rows, key=lambda r: r["qty"], reverse=True))
```

### Dataclass
Use: A record type for one row.
```python
from dataclasses import dataclass

@dataclass
class Order:
    id: int
    qty: int

print(Order(1001, 2))
```

### Generator
Use: Read a large file one line at a time. Memory use stays small.
```python
def read_lines(path):
    with open(path, encoding="utf-8") as f:
        yield from f

with open("three.txt", "w", encoding="utf-8") as f:
    f.write("a\nb\nc\n")
for line in read_lines("three.txt"):
    print(line.strip())
```
