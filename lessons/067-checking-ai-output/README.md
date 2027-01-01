# 067 Checking AI output: prove it before you use it
Part: Working like an engineer
Where: WORK (Python 3.9 or newer and pytest)
Time: 50 minutes (an estimate, not measured)

## Goal
Find faults in code that looks correct. You check a number by hand, write a test that fails, and repair the code.
AI tools write code fast. You stay responsible for the result.

## Problem card
A colleague gives you four functions from an AI tool. Each one has a short, confident description. Fill the four lines at the top of `work.py`.

1. Understand: what result does the person who reads the report need?
2. Plan: make the smallest input that can show a fault.
3. Carry out: work out the answer by hand, then run the code.
4. Look back: which check finds this fault the next time?

## Look first
Open `work.py`. Read `ai_average_wait`. Do not run it yet.
Three visits have the waits 10, unknown and 20 minutes. Write your answer for the average on paper.

Now open a black window in this lesson folder, type `python`, and type these lines.

```python
from work import *
print(ai_average_wait([10, None, 20]))
```

You must see `10.0`. Only two waits are known, so the right average is 15.

## Build
Write below the line `# YOUR CODE STARTS HERE`. Do not edit the `ai_` functions.
For each fault, write your function first with a new name and then its test. Run `python -m pytest work.py -q`.

### Step 1: The missing value
New idea: a good test fails on the faulty code and passes on the correct code.

1. Write `HAND_AVERAGE =` and your hand result.
2. Write `average_wait(waits)`. Use only known values. Return `None` if no value is known.
3. Write `test_average_wait()`. Assert the result for `[10, None, 20]`.
4. Run the tests. You must see `1 passed`.

### Step 2: The total that doubles
New idea: count the rows before and after a match. A lookup list with a repeated code counts a visit two times.

1. Type these lines at the `>>>` prompt.

```python
clinics = [{"code": "A", "name": "Eye"}, {"code": "A", "name": "Eye"}]
print(ai_clinic_totals([{"code": "A", "minutes": 30}], clinics))
```

You must see `{'Eye': 60}` for one visit of 30 minutes.

2. Write `clinic_totals(visits, clinics)`. Count each visit one time.
3. Put a visit with an unknown code under `"Unknown"`.
4. Write `test_clinic_totals()` with a repeated code.
5. Run the tests. You must see `2 passed`.

### Step 3: The date
New idea: `05/01/2026` is 5 January in UK data. Say the date format in the code.

1. Run `print(ai_month_of("05/01/2026"))`. You must see `5`.
2. Write `month_of(text)`. Use `datetime.strptime` with the format `"%d/%m/%Y"`.
3. Write `test_month_of()`. Choose a date that shows the fault.
4. Run the tests. You must see `3 passed`.

A date such as `05/05/2026` cannot show this fault.

### Step 4: The method that does not exist
New idea: a tool can write a method name from another library. Read the error, then read the documentation.

1. Run `ai_unique_codes(["A", "A"])`. You must see a line that ends with `'list' object has no attribute 'unique'`.
2. Write `unique_codes(codes)`. Return the codes sorted, in capital letters, with no spaces at the ends.
3. Skip `None` and empty text. Each code appears one time.
4. Write `test_unique_codes()`.
5. Run the tests. You must see `4 passed`.

### After the lesson: your review log
This part has no check. A teacher reads it.

1. Ask an AI tool for one small function that you need. Use invented data only.
2. In `notes/ai-review-log.md`, write the request and what you checked.
3. Write what was wrong, or write that you found no fault and how you looked.

Never give an AI tool patient data, work data or passwords. Follow the rules of your employer about AI tools.
This log is useful evidence for a job interview. Keep it honest.

## Explain it back
At the bottom of `work.py`, write 3 to 5 sentences after `# EXPLAIN:`. Answer these three questions. Write at least 40 words.

1. Why is code that runs not yet code that is correct?
2. Why must your test fail on the faulty function?
3. What will you check in each answer from an AI tool?

## Check
Type `python go.py check` in the course folder. Each of your tests must pass on your function and fail on the `ai_` function.
