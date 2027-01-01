# 016 Modules and environments: use other people's code
Part: Python basics
Where: WORK (Python 3.9 or newer, standard library only)
Time: 2 to 3 blocks of 33:33 (an estimate, not timed with students)

## Warm-up (from memory)
Use 10 minutes at most. A warm-up that fails is useful. It shows you what to learn again.

1. Make an empty file `warmup.py` in this folder.
2. Write `load_minutes` from lesson 015 again. Do not look at your old file.
3. Run it. Then compare it with your old file.

## Goal
Use code that other people wrote. You learn `import`, a tour of the standard library, your own module, `pip`, a virtual environment and `requirements.txt`.
A data engineer does not write everything alone. Knowing where to find a tool saves days.

## Look first
Open a black window in the folder `lessons/016-modules-and-environments`. Type `python` (Windows: `py`) and press Enter. Type these lines at the `>>>` prompt.

```python
import math
print(math.sqrt(16))
```

You must see `4.0`. A module is a file of Python code that you can load with `import`. The module `math` has maths tools. You call a tool with the module name, a dot and the tool name.
The standard library is the group of modules that come with Python. You do not need to install them.

When you change `work.py`, leave Python with `exit()` and start it again. Then type `from work import *`.

## Build
Write all your code in `work.py`, under the line `# YOUR CODE STARTS HERE`. Write the `import` lines at the top of the file, above the brief line.

### Step 1: Three ways to import
New idea: `import math` loads the module. `from math import pi` loads one name from it. `import datetime as dt` gives the module a short name. Study these lines.

```python
import math
from math import pi
print(round(pi, 2))
import datetime as dt
print((dt.date.fromisoformat("2024-02-01") - dt.date.fromisoformat("2024-01-01")).days)
import collections
c = collections.Counter("the cat and the hat".split())
print(c.most_common(1)[0][0])
```

You must see `3.14`, then `31`, then `the`. The function `date.fromisoformat` reads a text like `2024-02-01`. The difference of two dates has a `.days` part.
A `Counter` counts items like the dict loop in an earlier lesson. The method `.most_common(1)` gives a list with the top pair.

| Python says | It means | What to do |
|---|---|---|
| `ModuleNotFoundError: No module named 'pandsa'` | The module name has a typo, or you did not install it | Check the spelling, then use `pip install` |
| `ImportError: cannot import name 'sqroot' from 'math'` | The module has no tool with this name | Check the spelling in the documentation |

1. At the top of `work.py`, write `import math`, `import datetime` and `import collections`.
2. Write `hypotenuse(a, b)`. Return `math.hypot(a, b)`.
3. Write `days_between(start, end)`. Read both texts with `datetime.date.fromisoformat`. Return the `.days` of the difference.
4. Write `most_common_word(text)`. Use lower case, `.split()` and `collections.Counter`. Return the top word.
5. Restart Python. Type `from work import *`.
6. Type `print(hypotenuse(3, 4), days_between("2024-01-01", "2024-02-01"))`. You must see `5.0 31`.
7. Type `print(most_common_word("the cat and the hat"))`. You must see `the`.

### Step 2: More of the standard library
New idea: the standard library has a tool for most small jobs. Use the table to find one. The Python website has a page named "The Python Standard Library" with the full list.

| Module | What it does |
|---|---|
| `os` and `pathlib` | Work with folders and file names |
| `sys` | Information about Python itself |
| `json` and `csv` | Read and write these formats |
| `re` | Find patterns in text |
| `statistics` | Mean, median and more |
| `random` | Random numbers |
| `sqlite3` | A small SQL database in a file |
| `logging` | Write messages about what a program does |

Study these lines. The number in `Random(7)` is the seed. The same seed gives the same numbers every time.

```python
import random
rng = random.Random(7)
a = [rng.randint(1, 6) for _ in range(5)]
rng2 = random.Random(7)
b = [rng2.randint(1, 6) for _ in range(5)]
print(a == b, len(a))
import pathlib
p = pathlib.Path("data/sales_2024.csv")
print(p.stem, p.suffix)
```

You must see `True 5` and then `sales_2024 .csv`. A fixed seed makes a test repeat in the same way. The name `_` in the loop means that you do not use the value.

One trap belongs here. Do not name your own file like a standard module, for example `random.py`. Python then loads your file and not the real module.
You see a message that starts `AttributeError: module 'random' has no attribute 'randint'`. Rename your file to fix it.

1. Add `import random` and `import pathlib` at the top of `work.py`.
2. Write `seeded_rolls(n, seed)`. Make `rng = random.Random(seed)`. Return a list of `n` numbers from `rng.randint(1, 6)`.
3. Write `file_stem(path)`. Return `pathlib.Path(path).stem`.
4. Restart Python. Type `from work import *`.
5. Type `print(seeded_rolls(5, 7) == seeded_rolls(5, 7), len(seeded_rolls(5, 7)))`. You must see `True 5`.
6. Type `print(file_stem("data/sales_2024.csv"))`. You must see `sales_2024`.

### Step 3: Your own module
New idea: every Python file is a module. When you import it, Python runs the file from top to bottom. Study this file. Make a new file named `greeter.py` in your lesson folder.

```python
print("loading")

def hello():
    return "hello"
```

Leave Python. In the black window, type `python -c "import greeter; print(greeter.hello())"`. You must see `loading` and then `hello`.
The word `loading` is an unwanted side effect of the import.

Change `greeter.py` to this text.

```python
def hello():
    return "hello"

if __name__ == "__main__":
    print(hello())
```

Type the same command again. You must see only `hello`. Now type `python greeter.py`. You must see `hello` too.

Python sets `__name__` to `"__main__"` when you start a file. When another file imports it, `__name__` is the file name. So the block runs only when you start the file.

1. Write `main()` in `work.py`. Print `days: ` and the result of `days_between("2024-01-01", "2024-02-01")`.
2. At the end of the file, below `main`, write `if __name__ == "__main__":` and call `main()` in the next line.
3. Type `python work.py` in the black window. You must see `days: 31`.
4. Type `python -c "import work"`. You must see nothing. A module must be quiet when you import it.

You can delete `greeter.py` when you finish.

### Step 4: pip, venv and requirements.txt
New idea: `pip` installs packages. A package is code that other people publish on the website PyPI. A virtual environment (venv) is a private folder of packages for one project.
Two projects can then use two versions of a package. Make one now. Type these commands in the black window, in the lesson folder.

```text
python -m venv .venv
```

Then activate it. On Windows type `.venv\Scripts\activate`. On a Mac or Linux type `source .venv/bin/activate`. The line in the black window starts with `(.venv)`. Type these commands.

```text
python -c "import sys; print(sys.prefix != sys.base_prefix)"
pip list
pip install pytest
pip freeze
```

You must see `True`. The list from `pip list` depends on your Python. On Python 3.12 and newer, a new environment holds only `pip`. On Python 3.9 to 3.11, it holds `pip` and `setuptools`.

After the install, `pip freeze` shows a line that starts with `pytest==`. The version number is different over time.
Type `deactivate` to leave the environment. A `ModuleNotFoundError` for a package means that you did not install it in the active environment.

A requirements file lists the packages of a project, one per line. Study this text.

```text
# Packages for this project
pandas>=2.0
requests==2.31.0
```

The sign `>=` means this version or newer. The sign `==` means exactly this version. A line that starts with `#` is a comment. Another person types `pip install -r requirements.txt` and gets the same packages.

1. Replace `None` in `REQUIREMENTS` by a triple-quoted text. Write one comment line, `pandas>=2.0`, `pytest>=8.0` and `requests==2.31.0`.
   Start the text on the same line as the first `"""`. Do not press Enter after it. An empty first line makes the count at the end of this step 5, not 4.
2. Write `write_requirements(path)`. Write the text of `REQUIREMENTS` to the file at `path`.
3. Restart Python. Type `from work import *`.
4. Type `write_requirements("requirements.txt")`. Then type `with open("requirements.txt", encoding="utf-8") as f:`, press Enter, type `    print(len(f.read().splitlines()))` and press Enter twice. You must see `4`.

### Step 5: Read a requirements file
New idea: a small function can check a file for you. You split the text into lines, and cut each line into a name and a rule. Study this text and the answer.

```python
text = "# data\npandas>=2.0  # tables\n\nrequests\n"
```

Your function must give `{'pandas': '>=2.0', 'requests': ''}` for this text.
Your function skips the comment line and the empty line. It cuts the text after `#`. The package `requests` has no rule, so its rule is an empty text.

The module `re` helps you. The call `re.match(r"([A-Za-z0-9._-]+)\s*(.*)", line)` splits a line into the name and the rest. Then `match.group(1)` is the name and `match.group(2)` is the rest.

1. Add `import re` at the top of `work.py`.
2. Write `parse_requirements(text)`. Loop over `text.splitlines()`.
3. For each line, cut the part after `#` with `.split("#")[0]` and strip it. Skip it if it is empty.
4. Split the line into a name and a rule. Put them in a dict. Return the dict.
5. Restart Python. Type `from work import *`.
6. Type `print(parse_requirements("# data\npandas>=2.0  # tables\n\nrequests\n"))`. You must see `{'pandas': '>=2.0', 'requests': ''}`.
7. Type `print(parse_requirements(REQUIREMENTS))`. You must see `{'pandas': '>=2.0', 'pytest': '>=8.0', 'requests': '==2.31.0'}`.

### Step 6: A real problem, from an empty space
New idea: you write the whole function, also the `def` line. The file gives you no start.

You list the people who wait too long. The data is invented. The rule is a practice rule, not the real NHS rule.

`referrals` is a list of tuples. Each tuple is a code and a date text such as `"2025-01-01"`.

`today` is a date text. Days waited is `today` minus the referral date.

Keep a person when the days waited is more than `target_weeks * 7`.

Return a list of tuples: the code and the number of whole weeks waited.

Put the longest wait first. For equal waits, put the codes in order.

| referrals | today | You must return |
|---|---|---|
| `[("R3", "2025-01-01"), ("R2", "2025-05-01"), ("R1", "2025-01-01"), ("R4", "2025-02-01")]` | `"2025-07-01"` | `[("R1", 25), ("R3", 25), ("R4", 21)]` |

Fill the card in `work.py` before you write code. Write each answer on the same line as its label.

| Card line | Question that you answer |
|---|---|
| Understand | What goes in, what comes out, and which value can cause trouble? |
| Plan | Which small steps do you take, in plain words? |
| Carry out | What did you see when you ran each step? |
| Look back | How do you know that it is right? What do you do differently next time? |

Write the last two lines after your code runs. The function name and inputs are `over_target(referrals, today, target_weeks=18)`.

Do not ask an AI tool for this code. You can ask it to explain an error message.

Write `import datetime` at the top of the file. A list of tuples sorts by item one, then by item two. A negative number of days puts the longest first.

1. Write the card lines `Understand` and `Plan`.
2. Write your function under the card.
3. Restart Python. Type `from work import *`.
4. Type `print(over_target([("R3", "2025-01-01"), ("R2", "2025-05-01"), ("R1", "2025-01-01"), ("R4", "2025-02-01")], "2025-07-01"))`. You must see `[('R1', 25), ('R3', 25), ('R4', 21)]`.
5. Write the card lines `Carry out` and `Look back`.

If you are stuck for 10 minutes, make the input smaller. Print the value after each line.

## Explain it back
At the bottom of `work.py`, write 3 to 5 sentences after `# EXPLAIN:` in your own words. Start each line with `#`. Answer these three questions. Write at least 40 words.

1. What is the difference between `import math` and `from math import sqrt`?
2. Why do you use a virtual environment for each project?
3. What does `if __name__ == "__main__":` do?

## Check
Type `python go.py check` in a black window that is open in the course folder (the folder with `go.py`).
The checker calls your functions, starts `work.py` as a script, imports it, and tests the text of your requirements file. Read the first message only.
The checker does not test `pip` or the virtual environment. You must compare your own screen with the numbers in this lesson.
