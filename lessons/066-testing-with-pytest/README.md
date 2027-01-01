# 066 Testing with pytest: prove that your code works
Part: Working like an engineer
Where: WORK (Python 3.9 or newer and pytest)
Time: 60 minutes (an estimate, not measured)

## Goal
Write tests that find real bugs. You learn `pytest`, `pytest.raises`, `parametrize`, a fixture and `tmp_path`.
You write each function and each test in an empty file.

## Problem card
A daily load of attendance times gave a wrong total, and nobody saw it for a week. Fill the four lines at the top of `work.py`.

1. Understand: which rows can be wrong? Write three examples.
2. Plan: work out the right answer by hand before you write code.
3. Carry out: write one function and one test, then run the test.
4. Look back: do the good rows and the rejected rows add up to all the rows?

If you used one block of 33:33 and you are not done, stop after a passed test. Continue in the next block.

## Look first
Open a black window in this lesson folder. Make the file `first_test.py` with these lines.

```python
def double(number):
    return number * 2

def test_double():
    assert double(4) == 9
```

Type `python -m pytest first_test.py -q`. You must see `assert 8 == 9` and `1 failed`.
Change `9` to `8`. Run it again. You must see `1 passed`. Then delete the file.

A test is a function with a name that starts with `test_`. The word `assert` states one fact that must be true.

## Build
Write all code in `work.py`. Run your tests with `python -m pytest work.py -q`. Use these exact names.
A time is text such as `"2026-03-01 23:30"`. The function `datetime.fromisoformat` reads it.

### Step 1: The first function and test
New idea: choose the input and the answer first. Then write the code.

1. Write `wait_minutes(arrive, leave)`. It returns the whole minutes between the two times.
2. Write `test_wait_minutes()` with two asserts. One wait must go past midnight.
3. Run the tests. You must see `1 passed`.

From 10:00 to 11:30 is 90 minutes. From 23:30 to 00:15 on the next day is 45 minutes.

### Step 2: Test that an error occurs
New idea: wrong input must stop the code. `with pytest.raises(ValueError):` passes only if the code inside raises that error.

1. Change `wait_minutes`. If `leave` is before `arrive`, raise `ValueError("leave is before arrive")`.
2. Write `test_leave_before_arrive()`. Use `pytest.raises`.
3. Run the tests. You must see `2 passed`.

### Step 3: Many cases with one test
New idea: `parametrize` runs one test again for each set of values. Test at the edge of a rule.

```python
@pytest.mark.parametrize("number, expected", [(1, 2), (5, 10)])
def test_double(number, expected):
    assert double(number) == expected
```

1. Write `met_target(minutes)`. It returns `True` for 240 minutes or less.
2. Write `test_met_target` with `parametrize`. Use 239, 240 and 241.
3. Run the tests. You must see `5 passed`.

The 240 minutes here is a rule for this exercise only. Read the current official definition before you use it at work.

### Step 4: A fixture and rejected rows
New idea: a fixture is a function that makes test data. A test receives it by name.

```python
@pytest.fixture
def numbers():
    return [1, 2, 3]

def test_sum(numbers):
    assert sum(numbers) == 6
```

A row is a dictionary with the keys `id`, `arrive` and `leave`.

1. Write `split_rows(rows)`. It returns two lists: `good` and `rejected`.
2. Put a row with a wrong or empty time into `rejected` as `(id, "bad time")`. A row that leaves before it arrives is also a bad time.
3. Put a second good row with the same `id` into `rejected` as `(id, "duplicate")`.
4. Keep the order of the rows. A rejected row does not count as a seen `id`.
5. Write the fixture `rows` and the test `test_split_rows`.
6. Run the tests. You must see `6 passed`.

A missing time can be `""` or `None`. The function `fromisoformat` raises `ValueError` or `TypeError` for these.

### Step 5: Run it twice
New idea: `tmp_path` is a fixture from pytest. It gives a new empty folder for each test.

1. Write `save_new(path, rows)`. It adds rows to a JSON file and returns the number that it added.
2. Skip each row with an `id` that the file already has.
3. Write `test_save_new_twice(tmp_path)`. Save two rows two times.
4. Assert that the returns are `2` and then `0`.
5. Run the tests. You must see `7 passed`.

## Explain it back
At the bottom of `work.py`, write 3 to 5 sentences after `# EXPLAIN:`. Answer these three questions. Write at least 40 words.

1. Why do you work out the answer before you run the code?
2. Why do you test 240 and 241?
3. Why must a load give the same result when it runs twice?

## Check
Type `python go.py check` in the course folder. The checker also plants bugs in your functions. Your tests must find each bug.
