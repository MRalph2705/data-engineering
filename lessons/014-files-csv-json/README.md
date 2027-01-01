# 014 Files, csv and json: read and write data
Part: Python basics
Where: WORK (Python 3.9 or newer, standard library only)
Time: 2 to 3 blocks of 33:33 (an estimate, not timed with students)

## Warm-up (from memory)
Use 10 minutes at most. A warm-up that fails is useful. It shows you what to learn again.

1. Make an empty file `warmup.py` in this folder.
2. Write `site_report` from lesson 013 again. Do not look at your old file.
3. Run it. Then compare it with your old file.

## Goal
Read and write files. You learn `with open`, the `csv` module and the `json` module.
Most pipelines start with a file and end with a file. This lesson shows the three most common formats.

## Look first
Open a black window in the folder `lessons/014-files-csv-json`. Type `python` (Windows: `py`) and press Enter. Type these lines. Press Enter twice after the first block.

```python
with open("hello.txt", "w", encoding="utf-8") as f:
    f.write("hi\n")
    f.write("there\n")

with open("hello.txt", encoding="utf-8") as f:
    text = f.read()

print(repr(text))
print(len(text))
```

You must see `'hi\nthere\n'` and then `9`. The first block makes a new file named `hello.txt` in your folder. The second block reads it.

The text `\n` is one character: the newline. It ends a line. You can delete `hello.txt` when you finish.
When you change `work.py`, leave Python with `exit()` and start it again. Then type `from work import *`.

## Build
Write all your code in `work.py`, under the line `# YOUR CODE STARTS HERE`. Replace the line that starts with `raise` in each function.
The checker makes its own files in a temporary folder. It does not read your files.

### Step 1: Text files with with
New idea: a path is the name and place of a file, for example `hello.txt`. The word `open` gives you the file.
The mode says what you want to do: `"r"` read, `"w"` write (replace the old content) and `"a"` append (add at the end).

The block `with open(...) as f:` closes the file for you when the block ends. Study these lines. The name `text` comes from the Look first block.

```python
with open("hello.txt", encoding="utf-8") as f:
    for line in f:
        print(repr(line))
print(text.splitlines())
with open("hello.txt", "a", encoding="utf-8") as f:
    f.write("again\n")
with open("hello.txt", encoding="utf-8") as f:
    print(f.read().splitlines())
```

You must see `'hi\n'`, `'there\n'`, `['hi', 'there']` and `['hi', 'there', 'again']`. The method `.splitlines()` cuts text into lines and removes the newlines.
Always write `encoding="utf-8"`. This makes letters such as the e with an accent the same on every computer.

| Python says | It means | What to do |
|---|---|---|
| `FileNotFoundError: [Errno 2] No such file or directory: 'nope.txt'` | The file is not in the folder where Python runs | Check the name and the folder |
| `ValueError: I/O operation on closed file.` | You used the file after the `with` block ended | Put the code inside the block |

1. Write `write_lines(path, lines)`. Open the file with mode `"w"`. Write each text and a `"\n"`.
2. Write `read_lines(path)`. Return the lines as a list of texts without the newline.
3. Write `append_line(path, line)`. Open the file with mode `"a"`. Write the text and a `"\n"`.
4. Restart Python. Type `from work import *`.
5. Type `write_lines("a.txt", ["hi", "there"])` and then `print(read_lines("a.txt"))`. You must see `['hi', 'there']`.
6. Type `append_line("a.txt", "again")` and then `print(read_lines("a.txt"))`. You must see `['hi', 'there', 'again']`.

### Step 2: Read a csv file
New idea: a csv file is a text file where each line is a row and commas separate the values. The first line is the header with the column names.
The `csv` module reads it. The file `work.py` has a ready function that makes a sample file. Type this in Python.

```python
make_sample_csv("sample.csv")
import csv
with open("sample.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        print(row)
```

You must see `{'order_id': '1', 'region': 'north', 'quantity': '2', 'price': '3.50'}` and two more lines. The `DictReader` gives each row as a dict. The keys come from the header.

Look at the quotes. Every value is text, also the numbers. Study these lines.

```python
print("2" + "3")
print(int("2") + int("3"))
print(float("3.50") * 2)
```

You must see `23`, `5` and `7.0`. You must change text to numbers with `int()` and `float()`.

| Python says | It means | What to do |
|---|---|---|
| `ValueError: invalid literal for int() with base 10: 'abc'` | The text is not a whole number | Check the data in the file |
| `KeyError: 'qty'` | The header has no column with this name | Check the header spelling |

1. Write `read_sales(path)`. Open the file with `newline=""`. Loop over `csv.DictReader(f)`.
2. Make a new dict for each row. Use `int` for `order_id` and `quantity`. Use `float` for `price`. Keep `region` as text.
3. Return the list of dicts.
4. Restart Python. Type `from work import *`.
5. Type `rows = read_sales("sample.csv")` and then `print(len(rows))`. You must see `3`.
6. Type `print(rows[0])`. You must see `{'order_id': 1, 'region': 'north', 'quantity': 2, 'price': 3.5}`.

### Step 3: Add up and write a csv file
New idea: `csv.DictWriter` writes dicts as rows. You give it the column names. Study these lines.

```python
with open("out.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["region", "total"])
    writer.writeheader()
    writer.writerow({"region": "north", "total": 7.0})
with open("out.csv", newline="", encoding="utf-8") as f:
    print(f.read().splitlines())
```

You must see `['region,total', 'north,7.0']`. The word `newline=""` stops Windows from adding empty lines between the rows.

1. Write `total_by_region(rows)`. Use a dict as in the dict lesson. For each row add `quantity * price` to its region.
2. Round each total to 2 decimals. Return the dict.
3. Write `write_totals(path, totals)`. Write the header `region,total`. Write one row per region, sorted by region.
4. Restart Python. Type `from work import *` and then `totals = total_by_region(read_sales("sample.csv"))`.
5. Type `print(totals)`. You must see `{'north': 13.0, 'south': 10.0}`.
6. Type `write_totals("totals.csv", totals)` and then `print(read_lines("totals.csv"))`. You must see `['region,total', 'north,13.0', 'south,10.0']`.

### Step 4: json files
New idea: json is a text format for nested data. It has dicts, lists, text, numbers, `true`, `false` and `null`. APIs and config files use it. The `json` module has `dumps` and `loads` for text, and `dump` and `load` for files. Study these lines.

```python
import json
data = {"north": 7.0, "tags": ["a", "b"], "ok": True, "none": None}
text = json.dumps(data)
print(text)
print(json.loads(text) == data)
```

You must see `{"north": 7.0, "tags": ["a", "b"], "ok": true, "none": null}` and then `True`. Python `True` becomes `true`. Python `None` becomes `null`.

Json has limits. Study these lines.

```python
with open("d.json", "w", encoding="utf-8") as f:
    json.dump({"a": (1, 2), 3: "x"}, f)
with open("d.json", encoding="utf-8") as f:
    print(json.load(f))
```

You must see `{'a': [1, 2], '3': 'x'}`. The tuple came back as a list. The number key 3 came back as the text `'3'`.

| Python says | It means | What to do |
|---|---|---|
| `json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)` | The json text uses single quotes | Use double quotes |
| `TypeError: Object of type set is not JSON serializable` | Json has no set | Change the set to a list |

1. Write `save_json(path, data)`. Use `json.dump(data, f)` inside `with open(path, "w", ...)`.
2. Write `load_json(path)`. Use `json.load(f)` and return the result.
3. Write `csv_to_json(csv_path, json_path)`. Read the sales, add up the totals by region, and save them. Call your own functions.
4. Restart Python. Type `from work import *`.
5. Type `csv_to_json("sample.csv", "t.json")`. Then type `with open("t.json", encoding="utf-8") as f:`, press Enter, type `    print(f.read())` and press Enter twice. You must see `{"north": 13.0, "south": 10.0}`.
6. Type `print(load_json("t.json"))`. You must see `{'north': 13.0, 'south': 10.0}`.

### Step 5: A real problem, from an empty space
New idea: you write the whole function, also the `def` line. The file gives you no start.

A nightly file has bad rows. A load must keep the good rows, and must show the bad rows with a reason. Nothing can disappear.

The input file is a csv file with the header `id,minutes`.

A row is good when `id` is not empty and `minutes` holds only digits.

Write the good rows to `good_path` with the header `id,minutes`.

Write the bad rows to `bad_path` with the header `id,minutes,reason`.

The reason is `no id` or `bad minutes`. Test the `id` first.

Return a tuple: the number of good rows and the number of bad rows.

A second run must give the same two files.

| Row of the input | Goes to |
|---|---|
| `P1,35` | good |
| `,20` | bad, `no id` |
| `P2,abc` | bad, `bad minutes` |
| `P3,-4` | bad, `bad minutes` |
| `P4,0` | good |

Fill the card in `work.py` before you write code. Write each answer on the same line as its label.

| Card line | Question that you answer |
|---|---|
| Understand | What goes in, what comes out, and which value can cause trouble? |
| Plan | Which small steps do you take, in plain words? |
| Carry out | What did you see when you ran each step? |
| Look back | How do you know that it is right? What do you do differently next time? |

Write the last two lines after your code runs. The function name and inputs are `split_rows(in_path, good_path, bad_path)`.

Do not ask an AI tool for this code. You can ask it to explain an error message.

The method `.isdigit()` gives `True` when a text holds only digits. Make `in.csv` with the five rows first.

1. Write the card lines `Understand` and `Plan`.
2. Write your function under the card.
3. Restart Python. Type `from work import *`.
4. Type `print(split_rows("in.csv", "good.csv", "bad.csv"))`. You must see `(2, 3)`.
5. Write the card lines `Carry out` and `Look back`.

If you are stuck for 10 minutes, make the input smaller. Print the value after each line.

## Explain it back
At the bottom of `work.py`, write 3 to 5 sentences after `# EXPLAIN:` in your own words. Start each line with `#`. Answer these three questions. Write at least 40 words.

1. Why do you use `with open(...)`?
2. Why must you use `int()` and `float()` on csv values?
3. Which data does json change when you save it and load it again?

## Check
Type `python go.py check` in a black window that is open in the course folder (the folder with `go.py`).
The checker makes its own csv, text and json files in a temporary folder, and then calls your functions. Read the first message only.
