# 012 If and loops: make choices and repeat work
Part: Python basics
Where: WORK (Python 3.9 or newer, standard library only)
Time: 2 to 3 blocks of 33:33 (an estimate, not timed with students)

## Warm-up (from memory)
Use 10 minutes at most. A warm-up that fails is useful. It shows you what to learn again.

1. Make an empty file `warmup.py` in this folder.
2. Write `list_changes` from lesson 011 again. Do not look at your old file.
3. Run it. Then compare it with your old file.

## Goal
Make a program choose between actions and repeat an action. You learn `if`, `for`, `while`, `enumerate`, `zip` and list comprehensions.
A pipeline does the same step for every row. Loops are how you write that.

## Look first
Open a black window in the folder `lessons/012-if-and-loops`. Type `python` (Windows: `py`) and press Enter. Type these two lines. Then press Enter again on an empty line.

```python
for n in [1, 2, 3]:
    print(n * 2)
```

You must see `2`, `4` and `6` on three lines. A loop repeats the indented lines once for each item. The indent is 4 spaces. Python needs the empty line to know that the loop is complete.
When you change `work.py`, leave Python with `exit()` and start it again. Then type `from work import *`.

## Build
Write all your code in `work.py`, under the line `# YOUR CODE STARTS HERE`. Replace the line that starts with `raise` in each function. End each function with `return`.

### Step 1: Choose with if
New idea: `if` runs its lines only when a condition is `True`. A condition is a question with the answer `True` or `False`. Study these lines.

```python
amount = 50
if amount < 10:
    print("small")
elif amount < 100:
    print("medium")
else:
    print("large")
```

You must see `medium`. Python tests the conditions from the top. It runs the first block that is `True`. Each `if`, `elif` and `else` line ends with a colon.

Study these comparisons and joins.

```python
print(5 > 3, 5 == 3, 5 != 3, 3 <= 3)
print(True and False, True or False, not True)
```

You must see `True False True True` and then `False True False`. The sign `==` asks if two values are equal. The sign `=` gives a name to a value.

| Python says | It means | What to do |
|---|---|---|
| `SyntaxError: invalid syntax. Maybe you meant '==' or ':=' instead of '='?` | You wrote `=` in a condition | Write `==` |
| `SyntaxError: expected ':'` | A line of `if`, `for` or `while` has no colon | Add the colon at the end |
| `IndentationError: expected an indented block after 'if' statement on line 1` | The line after `if` has no indent | Add 4 spaces |
| `ZeroDivisionError: division by zero` | You divided by 0 | Test for 0 with `if` first |

Older versions of Python show a shorter text, for example only `invalid syntax`.

1. Write `size_label(amount)`. Return `"small"` below 10, `"medium"` below 100, and `"large"` in all other cases.
2. Write `safe_divide(a, b)`. If `b` is 0, return 0. Otherwise return `a / b`.
3. Write `is_valid_order(status, quantity)`. Return `True` when the status is `"paid"` or `"shipped"` and the quantity is above 0.
4. Restart Python. Type `from work import *`.
5. Type `print(size_label(5), size_label(50), size_label(100))`. You must see `small medium large`.
6. Type `print(safe_divide(10, 4), safe_divide(10, 0))`. You must see `2.5 0`.
7. Type `print(is_valid_order("paid", 3), is_valid_order("paid", 0), is_valid_order("cancelled", 3))`. You must see `True False False`.

### Step 2: Repeat with for
New idea: a loop can build a result. Make a variable before the loop. Change it inside the loop. Study these lines. Press Enter twice after the loop.

```python
total = 0
for n in [4, 8, 15]:
    total = total + n
print(total)
print(list(range(5)))
print(list(range(1, 5)))
```

You must see `27`, `[0, 1, 2, 3, 4]` and `[1, 2, 3, 4]`. The function `range(1, 5)` gives the numbers from 1 up to 4. It stops before the end number.
An `if` inside a loop counts only some items. Study this loop.

```python
count = 0
for n in [4, 12, 7, 20]:
    if n > 10:
        count += 1
print(count)
```

You must see `2`. The sign `+=` adds to a variable. The two indents show that the `if` is inside the loop.

Two errors belong to this step. The message `TypeError: 'int' object is not iterable` comes from `for n in 5`. A loop needs a list, not one number.
The message `IndentationError: unindent does not match any outer indentation level` means that two lines have a different number of spaces.

1. Write `sum_to(n)`. Use `range(1, n + 1)`. Return the sum of the numbers from 1 to `n`.
2. Write `total_over(numbers, limit)`. Return the sum of the numbers that are bigger than `limit`.
3. Write `count_over(numbers, limit)`. Return how many numbers are bigger than `limit`.
4. Restart Python. Type `from work import *`.
5. Type `print(sum_to(4), total_over([4, 12, 7, 20, 10], 10), count_over([4, 12, 7, 20, 10], 10))`. You must see `10 32 2`.

### Step 3: Repeat with while
New idea: a `while` loop repeats as long as its condition is `True`. You must change something inside the loop. If you do not, the loop never ends. Study these lines.

```python
n = 12345
digits = 0
while n > 0:
    n = n // 10
    digits += 1
print(digits)
```

You must see `5`. Each round cuts the last digit, because `//` drops the decimals. The loop stops when `n` is 0.

If a loop never ends, press Ctrl and C together. Python stops and shows the last line `KeyboardInterrupt`. This is not a fault. It is the way that you stop a program.

1. Write `digits_in(n)`. The number `n` is 1 or more. Use a `while` loop. Return the count of digits.
2. Write `days_to_reach(start, rate, target)`. A table grows by `rate` each day, so each day the size is `size * (1 + rate)`.
3. In `days_to_reach`, use a `while` loop. Count the days until the size is at least `target`. Return the days.
4. Restart Python. Type `from work import *`.
5. Type `print(digits_in(12345), digits_in(7))`. You must see `5 1`.
6. Type `print(days_to_reach(100, 0.10, 200), days_to_reach(100, 0.5, 1000))`. You must see `8 6`.

### Step 4: Numbers and pairs with enumerate and zip
New idea: `enumerate` gives the place number and the item. `zip` walks through two lists at the same time. Study these loops.

```python
for i, name in enumerate(["Ann", "Raj"], start=1):
    print(i, name)
for name, age in zip(["Ann", "Raj"], [31, 28]):
    print(name, age)
```

You must see `1 Ann`, `2 Raj`, `Ann 31` and `Raj 28`, each on its own line. Without `start=1`, `enumerate` counts from 0. The function `zip` stops at the end of the shorter list.

1. Write `numbered(items)`. Return a list of text like `1. Ann`. Count from 1. Use `enumerate`.
2. Write `pairs_to_dict(keys, values)`. Use `zip` in a loop. Return a dict that links each key to its value.
3. Write `positions_of(items, wanted)`. Return the list of places where an item is equal to `wanted`. Count from 0.
4. Restart Python. Type `from work import *`.
5. Type `print(numbered(["Ann", "Raj"]))`. You must see `['1. Ann', '2. Raj']`.
6. Type `print(pairs_to_dict(["a", "b"], [1, 2]), positions_of(["a", "b", "a"], "a"))`. You must see `{'a': 1, 'b': 2} [0, 2]`.

### Step 5: Build a list in one line
New idea: a list comprehension builds a new list from a loop in one line. The form is `[what for item in list if condition]`. Study these lines.

```python
print([n * n for n in [1, 2, 3]])
print([n for n in [1, 2, 3, 4, 5, 6] if n % 2 == 0])
print([s.strip() for s in [" a ", "b "]])
```

You must see `[1, 4, 9]`, `[2, 4, 6]` and `['a', 'b']`. The part `if n % 2 == 0` keeps only the even numbers. Read the first line as: n times n, for each n in the list.

1. Write `squares(numbers)`. Return a new list with the square of each number.
2. Write `evens(numbers)`. Return a new list with the even numbers only.
3. Write `clean_all(raw)`. Return a new list where each text has no spaces at the ends and is in title case.
4. Restart Python. Type `from work import *`.
5. Type `print(squares([1, 2, 3]), evens([1, 2, 3, 4, 5, 6]))`. You must see `[1, 4, 9] [2, 4, 6]`.
6. Type `print(clean_all([" ann ", "RAJ"]))`. You must see `['Ann', 'Raj']`.

### Step 6: A real problem, from an empty space
New idea: you write the whole function, also the `def` line. The file gives you no start.

An emergency department gives you the minutes that each person stayed. The numbers are invented. Some values are bad.

The input is a list. Each value is a number of minutes, or `None` when the time is not recorded.

A value of `None` or a value below 0 is bad. Do not count it as a person.

Return a dict with the keys `"seen"`, `"within"`, `"bad"` and `"percent"`.

`"seen"` is the number of good values. `"within"` is the number of good values of 240 or less.

`"percent"` is `within` out of `seen`, with 1 decimal. It is 0.0 when `seen` is 0.

| Input | You must return |
|---|---|
| `[30, 250, None, 240, -5]` | `{"seen": 3, "within": 2, "bad": 2, "percent": 66.7}` |
| `[]` | `{"seen": 0, "within": 0, "bad": 0, "percent": 0.0}` |

Fill the card in `work.py` before you write code. Write each answer on the same line as its label.

| Card line | Question that you answer |
|---|---|
| Understand | What goes in, what comes out, and which value can cause trouble? |
| Plan | Which small steps do you take, in plain words? |
| Carry out | What did you see when you ran each step? |
| Look back | How do you know that it is right? What do you do differently next time? |

Write the last two lines after your code runs. The function name and inputs are `four_hour_summary(waits)`.

Do not ask an AI tool for this code. You can ask it to explain an error message.

Test `value is None` before you compare the value with a number. This test asks: is there no value?

1. Write the card lines `Understand` and `Plan`.
2. Write your function under the card.
3. Restart Python. Type `from work import *`.
4. Type `print(four_hour_summary([30, 250, None, 240, -5]))`. You must see `{'seen': 3, 'within': 2, 'bad': 2, 'percent': 66.7}`.
5. Write the card lines `Carry out` and `Look back`.

If you are stuck for 10 minutes, make the input smaller. Print the value after each line.

## Explain it back
At the bottom of `work.py`, write 3 to 5 sentences after `# EXPLAIN:` in your own words. Start each line with `#`. Answer these three questions. Write at least 40 words.

1. When does a `for` loop stop, and when does a `while` loop stop?
2. Why does a `while` loop need a line that changes something?
3. What does a list comprehension do that a `for` loop with `append` also does?

## Check
Type `python go.py check` in a black window that is open in the course folder (the folder with `go.py`).
The checker calls each function with test values, including empty lists and edge values such as 10 and 100. Read the first message only.
