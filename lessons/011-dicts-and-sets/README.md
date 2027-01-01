# 011 Dicts and sets: look up, count and remove duplicates
Part: Python basics
Where: WORK (Python 3.9 or newer, standard library only)
Time: 2 to 3 blocks of 33:33 (an estimate, not timed with students)

## Warm-up (from memory)
Use 10 minutes at most. A warm-up that fails is useful. It shows you what to learn again.

1. Make an empty file `warmup.py` in this folder.
2. Write `top_two` from lesson 010 again. Do not look at your old file.
3. Run it. Then compare it with your old file.

## Goal
Find a value by its name, count things, and remove duplicates. You learn the dict and the set.
A dict count is the Python way to write `GROUP BY` with `COUNT`. A set is the Python way to write `DISTINCT`.

## Look first
Open a black window in the folder `lessons/011-dicts-and-sets`. Type `python` (Windows: `py`) and press Enter. Type these lines at the `>>>` prompt.

```python
ages = {"Ann": 31, "Raj": 28}
print(ages["Raj"])
```

You must see `28`. A dict (dictionary) is a group of pairs. Each pair has a key and a value. You give the key and the dict gives back the value.
Remember: when you change `work.py`, leave Python with `exit()` and start it again. Then type `from work import *`.

## Build
Write all your code in `work.py`, under the line `# YOUR CODE STARTS HERE`. Replace the line that starts with `raise` in each function. End each function with `return`.

### Step 1: Read and change a dict
New idea: `d[key]` reads a value. `d[key] = value` adds a pair or changes a pair. The method `.get(key, default)` gives the default when the key does not exist. Study these lines.

```python
ages = {"Ann": 31, "Raj": 28}
print(ages["Raj"])
ages["Eve"] = 45
print(ages)
print("Ann" in ages, "Bo" in ages)
print(ages.get("Bo"))
print(ages.get("Bo", 0))
```

You must see `28`, then `{'Ann': 31, 'Raj': 28, 'Eve': 45}`, then `True False`, then `None`, then `0`. The word `in` tests the keys.

Now type `ages["Bo"]`. You must see the last line `KeyError: 'Bo'`. In plain words: the dict has no key named `Bo`. The method `.get` does not give this error.

1. Write `price_of(prices, item)`. Return the price. If the item is not there, return 0. Use `.get`.
2. Write `with_price(prices, item, price)`. Copy the dict with `.copy()`. Set the price in the copy. Return the copy.
3. Restart Python. Type `from work import *` and then `prices = {"tea": 3, "cake": 5}`.
4. Type `print(price_of(prices, "cake"), price_of(prices, "milk"))`. You must see `5 0`.
5. Type `print(with_price(prices, "jam", 4))` and then `print(prices)`. You must see `{'tea': 3, 'cake': 5, 'jam': 4}` and then `{'tea': 3, 'cake': 5}`.

### Step 2: Keys, values and items
New idea: `.keys()` gives the keys. `.values()` gives the values. `.items()` gives the pairs as tuples. Study these lines.

```python
ages = {"Ann": 31, "Raj": 28, "Eve": 45}
print(list(ages.keys()))
print(list(ages.values()))
print(list(ages.items()))
print(sum(ages.values()))
print(sorted(ages))
print(sorted(ages.items()))
```

You must see `['Ann', 'Raj', 'Eve']`, `[31, 28, 45]`, `[('Ann', 31), ('Raj', 28), ('Eve', 45)]`, `104`, `['Ann', 'Eve', 'Raj']` and `[('Ann', 31), ('Eve', 45), ('Raj', 28)]`.
A dict keeps the order in which you add the pairs. The function `sorted` gives a new list in alphabetical order.

1. Write `total_value(prices)`. Return the sum of the values.
2. Write `item_names(prices)`. Return the keys as a sorted list.
3. Write `price_list(prices)`. Return the pairs as a sorted list of tuples.
4. Restart Python. Type `from work import *` and then `prices = {"tea": 3, "cake": 5, "jam": 4}`.
5. Type `print(total_value(prices), item_names(prices))`. You must see `12 ['cake', 'jam', 'tea']`.
6. Type `print(price_list(prices))`. You must see `[('cake', 5), ('jam', 4), ('tea', 3)]`.

### Step 3: Count with a dict
New idea: count with a dict. You need a `for` loop for this. A `for` loop repeats the lines under it once for each item. The next lesson explains loops in full. Study this loop.
Type the lines, then press Enter a second time on an empty line.

```python
for n in [1, 2, 3]:
    print(n * 2)
```

You must see `2`, `4` and `6` on three lines. The four spaces before `print` are the indent. They show which lines belong to the loop.

Now you count with a dict. For each item, add 1 to its count. The first time, the count does not exist. So you start from 0 with `.get`. Study this loop.

```python
counts = {}
for country in ["UK", "FR", "UK", "ES", "UK"]:
    counts[country] = counts.get(country, 0) + 1
```

Then type `print(counts)`. You must see `{'UK': 3, 'FR': 1, 'ES': 1}`. If you write `counts[country] += 1` on an empty dict, you see `KeyError: 'UK'`.
The key does not exist yet, so Python cannot add to it.

1. Write `count_items(items)`. Start with an empty dict. Loop over the items. Return the dict.
2. Restart Python. Type `from work import *`.
3. Type `print(count_items(["UK", "FR", "UK", "ES", "UK"]))`. You must see `{'UK': 3, 'FR': 1, 'ES': 1}`.
4. Type `print(count_items([]))`. You must see `{}`.

### Step 4: Remove duplicates with a set
New idea: a set holds each value one time. A set has no order. You write a set between curly brackets, or you make it with `set(...)`. Study these lines.

```python
ids = [3, 1, 3, 2, 1]
print(sorted(set(ids)))
print(len(set(ids)))
old = {1, 2, 3}
today = {2, 3, 4, 5}
print(sorted(today - old))
print(sorted(old & today))
print(3 in old)
```

You must see `[1, 2, 3]`, `3`, `[4, 5]`, `[2, 3]` and `True`. The sign `-` gives the values in the first set and not in the second. The sign `&` gives the values in both sets.
The empty curly brackets `{}` make an empty dict. For an empty set, write `set()`.

The message `TypeError: unhashable type: 'list'` comes from `{[1, 2]: "x"}`. A key or a set item cannot change, so a list is not allowed. Use a tuple.

1. Write `unique_sorted(items)`. Return the items without duplicates as a sorted list.
2. Write `new_ids(old_ids, today_ids)`. Return the sorted list of ids that are in `today_ids` and not in `old_ids`.
3. Write `in_both(a, b)`. Return the sorted list of values that are in both lists.
4. Restart Python. Type `from work import *`.
5. Type `print(unique_sorted([3, 1, 3, 2, 1]), new_ids([1, 2, 3], [2, 3, 4, 5]))`. You must see `[1, 2, 3] [4, 5]`.
6. Type `print(in_both([1, 2, 3], [3, 2, 9]))`. You must see `[2, 3]`.

### Step 5: A real problem, from an empty space
New idea: you write the whole function, also the `def` line. The file gives you no start.

You receive the patient codes on a waiting list for last week and for this week. The codes are invented.

Both inputs are lists of text. A code can appear more than one time.

Return a dict with the keys `"new"`, `"gone"` and `"stayed"`.

`"new"` is a sorted list of the codes that are only in this week. `"gone"` is the sorted list of codes only in last week.

`"stayed"` is the number of different codes that are in both weeks.

| last_week | this_week | You must return |
|---|---|---|
| `["A1", "A2", "A2", "A3"]` | `["A2", "A3", "A4"]` | `{"new": ["A4"], "gone": ["A1"], "stayed": 2}` |

Fill the card in `work.py` before you write code. Write each answer on the same line as its label.

| Card line | Question that you answer |
|---|---|
| Understand | What goes in, what comes out, and which value can cause trouble? |
| Plan | Which small steps do you take, in plain words? |
| Carry out | What did you see when you ran each step? |
| Look back | How do you know that it is right? What do you do differently next time? |

Write the last two lines after your code runs. The function name and inputs are `list_changes(last_week, this_week)`.

Do not ask an AI tool for this code. You can ask it to explain an error message.

You know `set`, `-`, `&`, `sorted` and `len`.

1. Write the card lines `Understand` and `Plan`.
2. Write your function under the card.
3. Restart Python. Type `from work import *`.
4. Type `print(list_changes(["A1", "A2", "A2", "A3"], ["A2", "A3", "A4"]))`. You must see `{'new': ['A4'], 'gone': ['A1'], 'stayed': 2}`.
5. Write the card lines `Carry out` and `Look back`.

If you are stuck for 10 minutes, make the input smaller. Print the value after each line.

## Explain it back
At the bottom of `work.py`, write 3 to 5 sentences after `# EXPLAIN:` in your own words. Start each line with `#`. Answer these three questions. Write at least 40 words.

1. What is the difference between `d[key]` and `d.get(key, 0)` when the key does not exist?
2. Why does `counts.get(country, 0) + 1` count correctly the first time?
3. What does a set remove, and what does it lose?

## Check
Type `python go.py check` in a black window that is open in the course folder (the folder with `go.py`).
The checker calls each function with test data. It also tests that your functions do not change the data that they receive. Read the first message only.
