# 017 Pandas first look: tables in Python
Part: Python basics
Where: WORK (Python 3.9 or newer, pandas installed)
Time: 2 to 3 blocks of 33:33 (an estimate, not timed with students)

## Warm-up (from memory)
Use 10 minutes at most. A warm-up that fails is useful. It shows you what to learn again.

1. Make an empty file `warmup.py` in this folder.
2. Write `over_target` from lesson 016 again. Do not look at your old file.
3. Run it. Then compare it with your old file.

## Goal
Work with a table in Python. You learn to read a csv text, pick columns, filter rows, group and add up, and join two tables.
You also learn why a data engineer moves to SQL or Spark when the table is big.

## Look first
Install pandas first. Open a black window and type `pip install pandas` (Windows: `py -m pip install pandas`). This can take a minute.
Then open a black window in the folder `lessons/017-pandas-first-look`. Type `python` (Windows: `py`) and press Enter. Type these lines at the `>>>` prompt.

```python
import io
import pandas as pd
text = "a,b\n1,2\n3,4\n5,6\n"
df = pd.read_csv(io.StringIO(text))
print(df.shape)
print(df)
```

You must see `(3, 2)` and then this table.

```text
   a  b
0  1  2
1  3  4
2  5  6
```

Pandas is a package for tables. A DataFrame is a table with named columns. The shape `(3, 2)` means 3 rows and 2 columns. The numbers on the left (0, 1, 2) are the index.
The function `io.StringIO(text)` makes a text look like a file, so you do not need a file.

If you see `ModuleNotFoundError: No module named 'pandas'`, pandas is not installed in the Python that you use. Run the install command again.

When you change `work.py`, leave Python with `exit()` and start it again. Then type `from work import *`.

## Build
Write all your code in `work.py`, under the line `# YOUR CODE STARTS HERE`. The file has two small tables as text: `ORDERS_CSV` and `CUSTOMERS_CSV`.
Every function returns a DataFrame or a number. Do not print inside the functions.

### Step 1: Read a table from text
New idea: `pd.read_csv` reads a csv file or a file-like object and gives a DataFrame. A DataFrame has `.shape`, `.columns` and `.head(n)` for the first `n` rows. One column is a Series. Study these lines.

```python
print(df["a"])
print(df["a"].sum())
```

You must see the three numbers of column `a` with the line `Name: a, dtype: int64`, and then `9`. A Series is one column. The word `int64` means whole numbers that use 8 bytes each.

1. Write `load_table(text)`. Return `pd.read_csv(io.StringIO(text))`. The file already has the `import` lines.
2. Restart Python. Type `from work import *`.
3. Type `df = load_table(ORDERS_CSV)` and then `print(df.shape)`. You must see `(8, 5)`.
4. Type `print(df.head(3))`. You must see the table below.
5. Type `print(df["quantity"].sum())`. You must see `24`.

```text
   order_id customer region  quantity  price
0         1      ann  north         2    3.5
1         2      raj  south         1   10.0
2         3      ann  north         5    1.2
```

### Step 2: Pick columns, add a column, filter rows
New idea: `df[["a", "b"]]` picks columns. `df["c"] = ...` adds a column. `df[condition]` keeps the rows where the condition is `True`. Study these lines on the small table.

```python
print(df[["a", "b"]])
df["c"] = df["a"] * 10
print(df[df["a"] > 1])
print(df[(df["a"] > 1) & (df["b"] < 6)])
```

You must see the two columns, then the rows with `a` above 1, and then only this row.

```text
   a  b   c
1  3  4  30
```

For two conditions, use `&` for and, `|` for or. Put each condition in round brackets. This is the same as `WHERE a > 1 AND b < 6` in SQL.

| Python says | It means | What to do |
|---|---|---|
| `KeyError: 'totl'` | The table has no column with this name | Check the spelling. Read the last line. The long lines above are inside pandas |
| `ValueError: The truth value of a Series is ambiguous. Use a.empty, a.bool(), a.item(), a.any() or a.all().` | You used `and` or `or` between two columns | Use `&` or `\|` and round brackets |

1. Write `names_and_quantity(df)`. Return the columns `customer` and `quantity`.
2. Write `with_total(df)`. Copy the table with `.copy()`. Add the column `total` as `quantity * price`. Return the copy.
3. Write `big_in_region(df, region, minimum)`. Keep the rows of this region with a `total` of at least `minimum`.
4. Restart Python. Type `from work import *` and then `df = load_table(ORDERS_CSV)`.
5. Type `t = with_total(df)` and then `print(t[["order_id", "total"]].head(3))`. You must see the table below.
6. Type `print("total" in df.columns)`. You must see `False`. Your function did not change `df`.
7. Type `print(big_in_region(t, "north", 6)["order_id"].tolist())`. You must see `[1, 3, 6]`.

```text
   order_id  total
0         1    7.0
1         2   10.0
2         3    6.0
```

### Step 3: Group and add up
New idea: `df.groupby("k")` makes one group for each value in the column `k`. Then you add up with `.sum()`. This is `GROUP BY` in SQL. Study these lines.

```python
g = pd.DataFrame({"k": ["x", "y", "x"], "v": [1, 2, 3]})
print(g.groupby("k", as_index=False)["v"].sum())
```

You must see this table.

```text
   k  v
0  x  4
1  y  2
```

The part `as_index=False` keeps `k` as a normal column. Without it, `k` becomes the index.

1. Write `total_by_region(df)`. The table has a `total` column. Group by `region`. Return the sum of `total` with the columns `region` and `total`.
2. Write `count_by_customer(df)`. Count the rows for each customer. Return the columns `customer` and `orders`.
3. Restart Python. Type `from work import *`, then `df = load_table(ORDERS_CSV)` and `t = with_total(df)`.
4. Type `print(total_by_region(t))`. You must see the first table below.
5. Type `print(count_by_customer(df))`. You must see the second table below.

```text
  region  total
0   east  16.00
1  north  23.00
2  south  11.98
3   west   3.00
```

```text
  customer  orders
0      ann       2
1       bo       1
2       cy       1
3      eve       2
4      raj       2
```

### Step 4: Join two tables
New idea: `left.merge(right, on="k", how="left")` joins two tables on a column. With `how="left"` you keep every row of the left table. This is `LEFT JOIN` in SQL. Study these lines.

```python
left = pd.DataFrame({"k": ["x", "y", "z"], "v": [1, 2, 3]})
right = pd.DataFrame({"k": ["x", "y"], "name": ["A", "B"]})
print(left.merge(right, on="k", how="left"))
```

You must see this table. The row `z` has no match, so pandas writes `NaN`. This means "not a number" and here it means "no value".

```text
   k  v name
0  x  1    A
1  y  2    B
2  z  3  NaN
```

Without `how="left"`, pandas drops the row `z`. This is an inner join. Data can disappear without an error, so always look at the number of rows after a join.

1. Write `add_tier(orders, customers)`. Return `orders.merge(customers, on="customer", how="left")`.
2. Restart Python. Type `from work import *`, then `df = load_table(ORDERS_CSV)` and `c = load_table(CUSTOMERS_CSV)`.
3. Type `m = add_tier(df, c)` and then `print(m.shape)`. You must see `(8, 6)`.
4. Type `print(m["tier"].isna().sum())`. You must see `1`. The customer `cy` is not in the customers table.

### Step 5: When pandas is not enough
New idea: pandas keeps the whole table in the memory of one computer. A table that is bigger than the memory does not fit. So you must know how much memory a table needs. Measure it.

1. Write `make_numbers(n)`. Return a DataFrame with the columns `a`, `b` and `c`. Each holds the numbers 0 to `n-1` as `int64`.
2. Write `bytes_per_row(df)`. Return `df.memory_usage(index=False).sum()` divided by `len(df)`.
3. Write `gigabytes_for(rows, bytes_each)`. Return `rows * bytes_each / 1e9`.
4. Restart Python. Type `from work import *`.
5. Type `n = make_numbers(1000)` and then `print(n.shape, bytes_per_row(n))`. You must see `(1000, 3) 24.0`.
6. Type `print(gigabytes_for(1_000_000, 24), gigabytes_for(1_000_000_000, 24))`. You must see `0.024 24.0`.

One million rows need 0.024 gigabytes. One billion rows of three whole numbers need 24 gigabytes, before you add text columns or make a copy.
Find out how much memory your own computer has. Compare it with 24 gigabytes. Many pandas steps also make a copy of the table, so you need more memory than the table size.

This is why a data engineer moves to other tools for big data. SQL runs inside the database server. The server reads the data from disk in parts and sends back only the answer.
Spark splits the table into partitions and runs the work on many computers at the same time. The ideas stay the same.

| Pandas | SQL |
|---|---|
| `pd.read_csv(...)` | `INSERT ... SELECT` from a table that already exists, the import wizard, or `BULK INSERT` |
| `df[["a", "b"]]` | `SELECT a, b` |
| `df[df["a"] > 1]` | `WHERE a > 1` |
| `df.groupby("k")["v"].sum()` | `SELECT k, SUM(v) ... GROUP BY k` |
| `left.merge(right, on="k", how="left")` | `LEFT JOIN ... ON` |

`BULK INSERT` needs bulk-load rights, for example the `ADMINISTER BULK OPERATIONS` permission. The administrator of a work machine can refuse these rights.
Then load the data with `INSERT ... SELECT` from a table that exists, or with the import wizard of SSMS.

Pandas is still the right tool for a small table, a quick look at data and a test of an idea.

### Step 6: A real problem, from an empty space
New idea: you write the whole function, also the `def` line. The file gives you no start.

You build the monthly table that a dashboard reads. The data is invented.

The input `df` has the columns `site`, `arrived` (a text such as `"2025-01-31"`) and `minutes`.

Return one row for each site and month. A month is a text such as `"2025-01"`.

The columns are `site`, `month`, `attendances`, `within` and `percent`, in this order.

`within` counts the stays of 240 minutes or less. `percent` is `within` out of `attendances`, with 1 decimal.

Sort by `site` and then by `month`. Do not change `df`.

| site | arrived | minutes |
|---|---|---|
| B | 2025-02-01 | 300 |
| A | 2025-01-05 | 100 |
| A | 2025-01-31 | 260 |
| A | 2025-02-01 | 240 |

Fill the card in `work.py` before you write code. Write each answer on the same line as its label.

| Card line | Question that you answer |
|---|---|
| Understand | What goes in, what comes out, and which value can cause trouble? |
| Plan | Which small steps do you take, in plain words? |
| Carry out | What did you see when you ran each step? |
| Look back | How do you know that it is right? What do you do differently next time? |

Write the last two lines after your code runs. The function name and inputs are `monthly_performance(df)`.

Do not ask an AI tool for this code. You can ask it to explain an error message.

Two tools help. `.str[:7]` cuts each text in a column. `.agg` makes more than one total for each group. The lines below show them on other data.

```python
d = pd.DataFrame({"when": ["2030-05-09", "2030-06-01"], "k": ["x", "x"], "v": [True, False]})
print(d["when"].str[:7].tolist())
print(d.groupby("k", as_index=False).agg(rows=("v", "size"), yes=("v", "sum")))
```

You must see `['2030-05', '2030-06']` and then one row with `x`, `2` and `1`.

To try your function, type this line first.

```python
data = pd.DataFrame({"site": ["B", "A", "A", "A"], "arrived": ["2025-02-01", "2025-01-05", "2025-01-31", "2025-02-01"], "minutes": [300, 100, 260, 240]})
```

1. Write the card lines `Understand` and `Plan`.
2. Write your function under the card.
3. Restart Python. Type `from work import *`.
4. Type `print(monthly_performance(data))`. You must see the rows `A 2025-01 2 1 50.0`, `A 2025-02 1 1 100.0` and `B 2025-02 1 0 0.0`.
5. Write the card lines `Carry out` and `Look back`.

If you are stuck for 10 minutes, make the input smaller. Print the value after each line.

## Explain it back
At the bottom of `work.py`, write 3 to 5 sentences after `# EXPLAIN:` in your own words. Start each line with `#`. Answer these three questions. Write at least 40 words.

1. Which SQL words do `groupby` and `merge` match?
2. Why does `how="left"` matter when you join two tables?
3. Why does a table of one billion rows not fit in pandas, and what do you use instead?

## Check
Type `python go.py check` in a black window that is open in the course folder (the folder with `go.py`).
The checker makes the same small tables, calls each function, and compares the answer with a plain Python calculation. Read the first message only.
The checker ran on one version of pandas. If your answer looks right and the check fails, tell your teacher the version from `pip show pandas`.
