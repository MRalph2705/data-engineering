# Testing and data quality
lessons: 015, 066
Test the code with pytest. Check the data after each step. In pipelines use raise, because python -O removes assert.

```python setup base
```

### Checks that stop a pipeline
Use: Unique key, no empty values, sensible range, known values, columns, row count.
```python
def check(table, expected_rows):
    problems = []
    if not table["OrderID"].is_unique:
        problems.append("duplicate OrderID")
    if table["Customer"].isna().any():
        problems.append("empty customer")
    if not table["Qty"].between(1, 1000).all():
        problems.append("Qty out of range")
    if set(table["Region"]) - {"North", "South", "East", "West"}:
        problems.append("unknown region")
    if list(table.columns)[:3] != ["OrderID", "OrderDate", "Customer"]:
        problems.append("layout changed")
    if len(table) != expected_rows:
        problems.append("rows lost or added")
    if problems:
        raise ValueError(", ".join(problems))
    return "ok"

rejected = 1
print(check(clean, expected_rows=len(df) - rejected))
try:
    check(df.assign(Qty=0), expected_rows=5)
except ValueError as error:
    print("stopped:", error)
```

### A pytest file with a fixture
Use: The same small data in many tests. Save as test_clean.py, then run pytest.
```python
from pathlib import Path
import subprocess, sys, textwrap

Path("test_clean.py").write_text(textwrap.dedent('''
    import pandas as pd
    import pytest

    def dedupe(raw):
        names = raw.assign(Customer=raw["Customer"].str.strip().str.title())
        return names.drop_duplicates().reset_index(drop=True)

    @pytest.fixture
    def raw():
        return pd.DataFrame({"Customer": [" acme ltd ", "Delta Ltd", "Delta Ltd"]})

    def test_trims_and_dedupes(raw):
        expected = pd.DataFrame({"Customer": ["Acme Ltd", "Delta Ltd"]})
        pd.testing.assert_frame_equal(dedupe(raw), expected)
'''), encoding="utf-8")
run = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_clean.py"],
                     capture_output=True, text=True)
print(run.stdout.strip().splitlines()[-1].split(" in ")[0])
```

### Data contracts as code
Use: For large projects. Libraries: pandera, Great Expectations.
```python
import pandera.pandas as pa

schema = pa.DataFrameSchema({
    "OrderID": pa.Column(int, unique=True),
    "Qty": pa.Column(int, pa.Check.gt(0)),
})
print(len(schema.validate(clean)), "rows pass")
```
