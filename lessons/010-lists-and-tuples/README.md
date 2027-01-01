# 010 Lists and tuples: values in order
Part: Python basics
Where: WORK (Python 3.9 or newer, standard library only)
Time: 2 to 3 blocks of 33:33 (an estimate, not timed with students)

## Warm-up (from memory)
Use 10 minutes at most. A warm-up that fails is useful. It shows you what to learn again.

1. Make an empty file `warmup.py` in this folder.
2. Write `site_label` from lesson 009 again. Do not look at your old file.
3. Run it. Then compare it with your old file.

## Goal
Keep many values in one place. You learn lists, tuples, indexes, slices, and the difference between changing a list and making a new one.
A row of data is often a tuple. A table is often a list of rows.

## Look first
Open a black window in the folder `lessons/010-lists-and-tuples`. Type `python` (Windows: `py`) and press Enter. Type these lines at the `>>>` prompt.

```python
scores = [70, 85, 90]
print(len(scores))
```

You must see `3`. A list is a group of values in order, written between square brackets. The function `len` counts the items.
Type `exit()` to leave Python. When you change `work.py`, leave Python and start it again. Then type `from work import *` to load your functions.

## Build
Write all your code in `work.py`, under the line `# YOUR CODE STARTS HERE`. Replace the line that starts with `raise` in each function.
End each function with `return`. Do not use `print` inside these functions.

### Step 1: Read a list
New idea: you read one item with its index (place number). The first index is 0. A negative index counts from the end. A slice `[start:end]` gives a new list. Study these lines.

```python
scores = [70, 85, 90]
print(scores[0])
print(scores[-1])
print(scores[1:])
print(scores[1:-1])
```

You must see `70`, `90`, `[85, 90]` and `[85]`. The slice stops before the end index. The slice `[1:-1]` removes the first and the last item.

Try `print(scores[5])`. You must see the last line `IndexError: list index out of range`. In plain words: the list has no item at place 5.
A list with 3 items has the places 0, 1 and 2.

1. Write `last_item(items)`. Return the last item. Use a negative index.
2. Write `middle(items)`. Return a new list without the first and the last item.
3. Restart Python. Type `from work import *`.
4. Type `print(last_item([70, 85, 90]), middle([70, 85, 90]))`. You must see `90 [85]`.
5. Type `print(middle([1, 2]))`. You must see `[]`. This is an empty list.

### Step 2: Change a list, or make a new one
New idea: a list can change after you make it. The method `.append(x)` adds `x` at the end. Study these lines.

```python
scores = [70, 85, 90]
scores.append(60)
print(scores)
a = [3, 1, 2]
b = a
b.append(9)
print(a)
c = a.copy()
c.append(5)
print(a)
print(c)
```

You must see `[70, 85, 90, 60]`, `[3, 1, 2, 9]`, `[3, 1, 2, 9]` and `[3, 1, 2, 9, 5]`. The line `b = a` does not copy the list. The names `a` and `b` point to the same list.
The method `.copy()` makes a new list. A change to `c` does not change `a`.

Sorting has the same trap. Study these lines. The list `a` is still `[3, 1, 2, 9]` here.

```python
print(sorted(a))
print(a)
x = a.sort()
print(x)
print(a)
```

You must see `[1, 2, 3, 9]`, `[3, 1, 2, 9]`, `None` and `[1, 2, 3, 9]`. The function `sorted(a)` gives a new list. The method `a.sort()` changes `a` and gives back `None`.
The message `AttributeError: 'NoneType' object has no attribute 'append'` comes from code such as `ages = ages.append(5)`. The name `ages` now holds `None`.

1. Write `with_item(items, new)`. Copy the list, add `new` at the end, and return the copy.
2. Write `sorted_desc(items)`. Return a new list with the biggest item first. Use `sorted` with `reverse=True`.
3. Restart Python. Type `from work import *` and then `data = [3, 1, 2]`.
4. Type `print(with_item(data, 9))` and then `print(data)`. You must see `[3, 1, 2, 9]` and then `[3, 1, 2]`.
5. Type `print(sorted_desc(data))` and then `print(data)`. You must see `[3, 2, 1]` and then `[3, 1, 2]`.

### Step 3: Tools for numbers in a list
New idea: Python has built-in tools for a list. Built-in means that you do not need to import anything. Study these lines.

```python
scores = [70, 85, 90]
print(sum(scores), min(scores), max(scores))
print(sum(scores) / len(scores))
print(85 in scores, 99 in scores)
```

You must see `245 70 90`, then `81.66666666666667`, then `True False`. The word `in` asks: is this value in the list? The answer is `True` or `False`.
These two words are the type `bool`.

1. Write `average(numbers)`. Return the sum divided by the count.
2. Write `spread(numbers)`. Return the biggest number minus the smallest number.
3. Write `is_known(items, value)`. Return the answer of the word `in`.
4. Restart Python. Type `from work import *`.
5. Type `print(average([70, 85, 90, 55]), spread([70, 85, 90, 55]))`. You must see `75.0 35`.
6. Type `print(is_known([70, 85, 90], 85), is_known([70, 85, 90], 99))`. You must see `True False`.

### Step 4: Tuples and rows
New idea: a tuple is like a list that cannot change. You write it between round brackets. A tuple is good for one row of data with a fixed shape. Study these lines.

```python
pair = ("Ann", 31)
print(pair[0], len(pair))
name, age = pair
print(name)
print(age)
```

You must see `Ann 2`, then `Ann`, then `31`. The line `name, age = pair` unpacks the tuple. It puts each item of the tuple in its own name.

Two errors belong to this step. The message `TypeError: 'tuple' object does not support item assignment` means that you tried to change a tuple.
The message `ValueError: not enough values to unpack (expected 3, got 2)` means that the number of names and the number of items are different.

A table is a list of rows. Study these lines.

```python
rows = [("Ann", 31), ("Raj", 28)]
print(rows[1])
print(rows[1][0])
```

You must see `('Raj', 28)` and then `Raj`. The first index picks the row. The second index picks an item in the row.

1. Write `min_max(numbers)`. Return the tuple `(smallest, biggest)`.
2. Write `swap(pair)`. Unpack the pair into two names. Return a new tuple with the two items in the other order.
3. Write `describe_row(row)`. Unpack `(name, age)`. Return text like `Ann is 31`.
4. Write `name_at(rows, position)`. Return the name of the row at that position.
5. Restart Python. Type `from work import *`.
6. Type `print(min_max([3, 1, 2]), swap(("a", "b")))`. You must see `(1, 3) ('b', 'a')`.
7. Type `print(describe_row(("Ann", 31)), name_at([("Ann", 31), ("Raj", 28)], 1))`. You must see `Ann is 31 Raj`.

### Step 5: A real problem, from an empty space
New idea: you write the whole function, also the `def` line. The file gives you no start.

A manager wants the two busiest days of a week, and the total of all the other days.

The input is a list of two or more whole numbers.

Return a tuple. Item one is a list of the two biggest numbers, biggest first. Item two is the sum of the rest.

Do not change the list that you receive.

| Input | You must return |
|---|---|
| `[4, 9, 2, 7]` | `([9, 7], 6)` |
| `[5, 5]` | `([5, 5], 0)` |

Fill the card in `work.py` before you write code. Write each answer on the same line as its label.

| Card line | Question that you answer |
|---|---|
| Understand | What goes in, what comes out, and which value can cause trouble? |
| Plan | Which small steps do you take, in plain words? |
| Carry out | What did you see when you ran each step? |
| Look back | How do you know that it is right? What do you do differently next time? |

Write the last two lines after your code runs. The function name and inputs are `top_two(counts)`.

Do not ask an AI tool for this code. You can ask it to explain an error message.

You know `sorted`, a slice, `sum` and a tuple.

1. Write the card lines `Understand` and `Plan`.
2. Write your function under the card.
3. Restart Python. Type `from work import *`.
4. Type `print(top_two([4, 9, 2, 7]))`. You must see `([9, 7], 6)`.
5. Write the card lines `Carry out` and `Look back`.

If you are stuck for 10 minutes, make the input smaller. Print the value after each line.

## Explain it back
At the bottom of `work.py`, write 3 to 5 sentences after `# EXPLAIN:` in your own words. Start each line with `#`. Answer these three questions. Write at least 40 words.

1. Why does `b = a` not make a copy of a list?
2. What is the difference between `sorted(a)` and `a.sort()`?
3. When do you use a tuple and not a list?

## Check
Type `python go.py check` in a black window that is open in the course folder (the folder with `go.py`).
The checker calls each function with test lists. It also tests that your functions do not change the list that they receive. Read the first message only.
