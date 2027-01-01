# 015 Errors and tests: read, catch, raise and test
Part: Python basics
Where: WORK (Python 3.9 or newer, standard library only)
Time: 2 to 3 blocks of 33:33 (an estimate, not timed with students)

## Warm-up (from memory)
Use 10 minutes at most. A warm-up that fails is useful. It shows you what to learn again.

1. Make an empty file `warmup.py` in this folder.
2. Write `split_rows` from lesson 014 again. Do not look at your old file.
3. Run it. Then compare it with your old file.

## Goal
Meet errors without fear. You learn to read a traceback from the bottom and to catch an error with `try` and `except`.
You also learn to raise your own error and to write three tests with `assert`.
Pipelines fail on bad data every day. A good engineer handles it on purpose.

## Look first
Open a black window in the folder `lessons/015-errors-and-tests`. Type `python` (Windows: `py`) and press Enter. Type these lines at the `>>>` prompt.

```python
print(int("12") + 1)
int("abc")
```

You must see `13`. Then you must see an error. Its last line is `ValueError: invalid literal for int() with base 10: 'abc'`.

An error (also called an exception) stops the program and prints a message. The text `abc` is not a whole number, so `int` cannot change it.
When you change `work.py`, leave Python with `exit()` and start it again. Then type `from work import *`.

## Build
Write all your code in `work.py`, under the line `# YOUR CODE STARTS HERE`. Do not edit `parse_price` and `total_price`. They are the code that you study.

### Step 1: Read a traceback from the bottom
New idea: when an error happens, Python prints a traceback. A traceback is the list of function calls that led to the error. Read it from the bottom. Type these lines.

```python
from work import *
total_price(["$3.50", "$2.00", "oops"])
```

You must see this text. The path before `work.py` is different on your computer.

```text
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
  File ".../work.py", line 19, in total_price
    total += parse_price(text)
  File ".../work.py", line 12, in parse_price
    return float(text.replace("$", ""))
ValueError: could not convert string to float: 'oops'
```

Python 3.11 and newer also draw `^^^` marks under the code. Read in this order:

1. The last line is the error. `ValueError` is the type. The text after it is the reason.
2. The line above shows where it happened: the function `parse_price` and the code line.
3. The lines above that show who called it: `total_price`, and before that your own line.

In plain words: the function `total_price` called `parse_price` with the text `oops`. The function `float` cannot read it.

1. Find the four lines that start with `ERROR_TYPE`, `ERROR_FUNCTION`, `CALLED_BY` and `BAD_VALUE` in `work.py`.
2. Replace each `None` with text in quotes. Use what you read in the traceback.
3. Type `python go.py check` in the second window. The first message tells you which name is wrong.

### Step 2: Catch an error with try and except
New idea: `try` runs code. If an error of the named type happens, Python jumps to `except` and the program goes on. Study these lines.

```python
try:
    int("abc")
except ValueError:
    print("not a number")
```

You must see `not a number`. You can also keep the error. Study this line.

```python
try:
    int("abc")
except ValueError as error:
    print(error)
```

You must see `invalid literal for int() with base 10: 'abc'`.

Always name the error type. A bare `except:` catches every error, also your own typing mistakes, and hides them.

A `None` is a different fault. Type `int(None)` inside `try` and `except ValueError`. You must see a `TypeError`. The last line is like `TypeError: int() argument must be a string, a bytes-like object or a real number, not 'NoneType'`. The wording can differ on Python 3.9.

The `except ValueError` does not catch it. This is good, because you want to see it.

1. Write `safe_int(text, default=0)`. Use `try` with `int(text)`. In `except ValueError`, return the default.
2. Write `parse_prices(texts)`. Loop over the texts. In a `try`, call `parse_price` and add the result to a list.
3. In the `except ValueError` of `parse_prices`, write the word `pass`. This means do nothing, so the bad text does not enter the list.
4. Restart Python. Type `from work import *`.
5. Type `print(safe_int("42"), safe_int("abc"), safe_int("3.5", -1))`. You must see `42 0 -1`.
6. Type `print(parse_prices(["$3.50", "oops", "$2"]))`. You must see `[3.5, 2.0]`.

### Step 3: Raise your own error
New idea: `raise` makes an error on purpose. Use it when the input is wrong, so that the bad value does not travel on in the pipeline. Study these lines.

```python
def percent(part, whole):
    if whole == 0:
        raise ValueError("whole must not be 0")
    return round(part / whole * 100, 1)

print(percent(1, 4))
percent(1, 0)
```

You must see `25.0`. Then you must see the last line `ValueError: whole must not be 0`. Choose the type that fits. `ValueError` means the value is wrong. `TypeError` means the type is wrong.

The function `isinstance(5, int)` tests the type. It gives `True`. The call `isinstance("5", int)` gives `False`.

1. Write `percent(part, whole)`. Copy the idea of the example above. Use the same message.
2. Write `check_age(age)`. If `age` is not an `int`, raise `TypeError("age must be a whole number")`.
3. In `check_age`, if the age is below 0 or above 120, raise `ValueError("age must be between 0 and 120")`.
4. Return the age when it is right.
5. Restart Python. Type `from work import *`.
6. Type `print(percent(1, 3), check_age(31))`. You must see `33.3 31`.
7. Type `check_age(121)`. You must see the last line `ValueError: age must be between 0 and 120`.

### Step 4: Write three tests with assert
New idea: a test is a function that checks one fact. The word `assert` stops with an `AssertionError` if the fact is false. Study these lines.

```python
assert 1 + 1 == 2
assert 1 + 1 == 3
```

The first line shows nothing. The second line shows the last line `AssertionError`. You can add a message: `assert x == 3, "x must be 3"` gives `AssertionError: x must be 3`.

Now write the function `clamp(value, low, high)`. It keeps a value inside a range. For example `clamp(15, 0, 10)` gives 10. Then write three tests. A test function has a name that starts with `test_`.

```python
def test_clamp_above_the_range():
    assert clamp(15, 0, 10) == 10
```

1. Write `clamp(value, low, high)`. Return `low` if the value is smaller. Return `high` if it is bigger. Return the value in all other cases.
2. At the bottom of `work.py`, write the test `test_clamp_above_the_range` as in the example.
3. Write a second test for a value below the range. Write a third test for a value inside the range.
4. Type `python -m pytest work.py -q` in the first black window (Python closed). You must see a line with `3 passed`.
5. Type `python go.py check` in the second window. It also tests your tests with wrong versions of `clamp`.

The checker hides bugs in `clamp` on purpose. Your tests must fail for each bug. A test that cannot fail does not protect you.

The message `NameError: name 'clamp' is not defined` in a test means that you misspelled the name.
In a pytest report, the line `assert 9 == 10` means that your code gave 9 and the test expected 10.

### Step 5: A real problem, from an empty space
New idea: you write the whole function, also the `def` line. The file gives you no start.

A load must not stop for one bad value. It must stop when the file is clearly broken.

The input is a list of texts.

A good text is a whole number of 0 or more. Spaces before or after the number are allowed.

Return a tuple. Item one is the list of good numbers. Item two is a list of the bad values.

Each bad value is a tuple of its place and its text. The first place is 1.

Raise `ValueError("too many bad rows")` when more than half of the texts are bad.

| Input | Result |
|---|---|
| `["30", "x", "45", "-1"]` | `([30, 45], [(2, "x"), (4, "-1")])` |
| `["x", "y", "3"]` | `ValueError: too many bad rows` |
| `[]` | `([], [])` |

Fill the card in `work.py` before you write code. Write each answer on the same line as its label.

| Card line | Question that you answer |
|---|---|
| Understand | What goes in, what comes out, and which value can cause trouble? |
| Plan | Which small steps do you take, in plain words? |
| Carry out | What did you see when you ran each step? |
| Look back | How do you know that it is right? What do you do differently next time? |

Write the last two lines after your code runs. The function name and inputs are `load_minutes(texts)`.

Do not ask an AI tool for this code. You can ask it to explain an error message.

You know `try`, `except ValueError`, `raise` and `enumerate`.

1. Write the card lines `Understand` and `Plan`.
2. Write your function under the card.
3. Restart Python. Type `from work import *`.
4. Type `print(load_minutes(["30", "x", "45", "-1"]))`. You must see `([30, 45], [(2, 'x'), (4, '-1')])`.
5. Write the card lines `Carry out` and `Look back`.

If you are stuck for 10 minutes, make the input smaller. Print the value after each line.

## Explain it back
At the bottom of `work.py`, write 3 to 5 sentences after `# EXPLAIN:` in your own words. Start each line with `#`. Answer these three questions. Write at least 40 words.

1. In which order do you read a traceback, and what does each part tell you?
2. Why do you write `except ValueError` and not only `except`?
3. What does a test protect you from when you change code next month?

## Check
Type `python go.py check` in a black window that is open in the course folder (the folder with `go.py`).
The checker runs the traceback of `total_price`, calls your functions, and tries your three tests on wrong versions of `clamp`. Read the first message only.
