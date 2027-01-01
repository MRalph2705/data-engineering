# Files and paths
lessons: 014
Use pathlib for paths. Use `with` to open files, so Python always closes them.

```python setup
from pathlib import Path
import csv, json

landing = Path("data/landing")
landing.mkdir(parents=True, exist_ok=True)
for month in ("03", "04"):
    (landing / f"sales_2026_{month}.csv").write_text("OrderID,Qty\n1001,2\n1002,10\n", encoding="utf-8")
```

### Join and list paths
Use: Find all monthly files in a folder.
```python
for path in sorted(landing.glob("sales_*.csv")):
    print(path.name, path.stat().st_size > 0)
```

### Make a folder and move a file
Use: Archive a file after a successful load.
```python
archive = Path("data/archive")
archive.mkdir(parents=True, exist_ok=True)
source = landing / "sales_2026_03.csv"
source.rename(archive / source.name)
print(sorted(p.name for p in archive.iterdir()))
```
Trap: on Windows, rename fails when the target file exists. Use replace() to overwrite.

### Read CSV without pandas
Use: One row at a time. Every value is text.
```python
with open(landing / "sales_2026_04.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        print(row["OrderID"], int(row["Qty"]))
```

### JSON
Use: Read settings. Save a run summary.
```python
with open("summary.json", "w", encoding="utf-8") as f:
    json.dump({"rows": 5, "ok": True}, f, indent=2)
with open("summary.json", encoding="utf-8") as f:
    print(json.load(f))
```

### Example: load first, then archive
Use: Process new files. Move them only after the data is safe.
```python
import pandas as pd

archive = Path("data/archive")
archive.mkdir(parents=True, exist_ok=True)
paths = sorted(landing.glob("sales_*.csv"))
all_sales = pd.concat(
    [pd.read_csv(p).assign(SourceFile=p.name) for p in paths], ignore_index=True)
all_sales.to_csv("loaded.csv", index=False)        # stands for your database load
for p in paths:                                    # only after the load succeeded
    p.replace(archive / p.name)
print(len(all_sales), "rows,", len(paths), "files archived")
```
Trap: if you move a file before the load succeeds, a failed run loses it from the queue.
