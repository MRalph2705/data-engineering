# 013 Functions: write code that you can use again
Part: Python basics
Where: WORK (Python 3.9 or newer, standard library only)
Time: 2 to 3 blocks of 33:33 (an estimate, not timed with students)

## Warm-up (from memory)
Use 10 minutes at most. A warm-up that fails is useful. It shows you what to learn again.

1. Make an empty file `warmup.py` in this folder.
2. Write `four_hour_summary` from lesson 012 again. Do not look at your old file.
3. Run it. Then compare it with your old file.

## Goal
Write your own functions. You learn arguments, `return`, default values and docstrings. You also learn one rule: a function must not print what it must return.
A pipeline is a chain of small functions. Each one does one job.

## Look first
Open a black window in the folder `lessons/013-functions`. Type `python` (Windows: `py`) and press Enter. Type these lines. Press Enter twice after the function.

```python
def double(number):
    return number * 2

print(double(4))
```

You must see `8`. The word `def` starts a function. The name `number` is a parameter, a name for a value that the function receives. The value that you give in `double(4)` is the argument.

You have used functions since the first lesson. Now you write them. When you change `work.py`, leave Python with `exit()` and start it again. Then type `from work import *`.

## Build
Write all your code in `work.py`, under the line `# YOUR CODE STARTS HERE`. The file has the `def` line of each function. Replace the line that starts with `raise`.

### Step 1: Parameters and return
New idea: `return` ends the function and gives a value back to the line that called it. The caller can use that value. Look at `double` above again.
The first line has the name, the parameters in round brackets, and a colon. The body has an indent of 4 spaces.

1. Write `double(number)`. Return the number multiplied by 2.
2. Write `full_name(first, last)`. Return the two names with a space between them.
3. Restart Python. Type `from work import *`.
4. Type `print(double(4), double("ab"))`. You must see `8 abab`.
5. Type `print(full_name("Ann", "Lee"))`. You must see `Ann Lee`.

### Step 2: Return, do not print
New idea: `print` shows a value on the screen. `return` gives the value back to the code. A function that only prints gives back `None`. Study these lines.

```python
def show_double(number):
    print(number * 2)

result = show_double(4)
print(result)
```

You must see `8` and then `None`. The first `8` comes from the `print` inside the function. The value of `result` is `None`, because the function has no `return`.
Now try `show_double(4) + 1`. You must see the last line `TypeError: unsupported operand type(s) for +: 'NoneType' and 'int'`. In plain words: you tried to add 1 to nothing.

A function that returns a value is easy to use again. The caller decides what to do with it. Study these lines.

```python
def add_tax(price, rate):
    return round(price * (1 + rate), 2)

print(add_tax(100, 0.2))
```

You must see `120.0`. The checker tests this rule. If your function prints, the check fails.

1. Write `add_tax(price, rate)`. Return `price * (1 + rate)` rounded to 2 decimals. Do not print.
2. Write `report_line(price, rate)`. Call `add_tax` inside it. Return text like `Price with tax: 120.00`.
3. Restart Python. Type `from work import *`.
4. Type `result = add_tax(100, 0.2)` and then `print(result + 1)`. You must see `121.0`.
5. Type `print(report_line(100, 0.2))`. You must see `Price with tax: 120.00`.

Two errors belong to this step. Type `add_tax(100)`. You must see the last line `TypeError: add_tax() missing 1 required positional argument: 'rate'`.
Type `add_tax(100, 0.2, 5)`. You must see `TypeError: add_tax() takes 2 positional arguments but 3 were given`. The number of arguments must match the number of parameters.

### Step 3: Default values
New idea: a parameter can have a default value. The caller can leave the argument out. You can also name an argument when you call a function. Study these lines.

```python
def greet(name, greeting="Hello"):
    return f"{greeting}, {name}"

print(greet("Ann"))
print(greet("Ann", "Hi"))
print(greet("Ann", greeting="Hey"))
```

You must see `Hello, Ann`, `Hi, Ann` and `Hey, Ann`. The part `greeting="Hey"` in a call is a keyword argument. It names the parameter.

1. Write `price_with_tax(price, rate=0.2)`. Return the price plus tax, rounded to 2 decimals.
2. Write `greet(name, greeting="Hello")`. Return text like `Hello, Ann`.
3. Restart Python. Type `from work import *`.
4. Type `print(price_with_tax(100), price_with_tax(100, rate=0.5))`. You must see `120.0 150.0`.
5. Type `print(greet("Ann"), greet("Ann", greeting="Hey"))`. You must see `Hello, Ann Hey, Ann`.

### Step 4: The list default trap
New idea: never use a list as a default value. Python makes the default one time, and all calls share it. Study this function.

```python
def bad(item, bucket=[]):
    bucket.append(item)
    return bucket

print(bad("a"))
print(bad("b"))
```

You must see `['a']` and then `['a', 'b']`. The second call remembers the first call. The fix: use `None` as the default. Then make a new list inside the function when the value is `None`.

1. Write `add_to(item, bucket=None)`. If `bucket` is `None`, use an empty list. Return a new list with the item at the end.
2. Restart Python. Type `from work import *`.
3. Type `print(add_to("a"), add_to("b"), add_to("c", ["x"]))`. You must see `['a'] ['b'] ['x', 'c']`.

### Step 5: Names that live inside a function
New idea: a name that you make inside a function is local. It does not exist outside the function. Small functions can call each other. Study these lines.

```python
def f():
    inside = 5
    return inside

print(f())
print(inside)
```

You must see `5`. Then you must see the last line `NameError: name 'inside' is not defined`. The name `inside` died when the function ended. Only the returned value stays.

Now study two small functions. One calls the other.

```python
def normalize(text):
    return text.strip().lower()

def count_words(text):
    return len(normalize(text).split())

print(count_words("  The cat SAT  "))
```

You must see `3`.

1. Write `normalize(text)`. Remove the spaces at the ends and use lower case. Return the text.
2. Write `count_words(text)`. Call `normalize` inside it. Return the number of words.
3. Write `average_word_length(text)`. Return the average letters per word, rounded to 2 decimals. For empty text, return 0.
4. Restart Python. Type `from work import *`.
5. Type `print(count_words("  The cat SAT  "), average_word_length("aa bbbb"))`. You must see `3 3.0`.

### Step 6: Docstrings
New idea: a docstring is a text in triple quotes on the first line of the body. It tells the reader what the function does. Python keeps it, so tools can show it. Study these lines.

```python
def area(width, height):
    """Return the area of a rectangle."""
    return width * height

print(area.__doc__)
```

You must see `Return the area of a rectangle.`. You can also type `help(area)` to see it. Type `q` to leave the help screen if it stays open.

1. Add a docstring of 3 words or more to these seven functions: `add_tax`, `report_line`, `price_with_tax`, `greet`, `add_to`, `normalize` and `count_words`. All seven exist now.
2. Write `first_doc_line(function)`. Return the first line of `function.__doc__`. If the docstring is `None`, return an empty text.
3. Restart Python. Type `from work import *`.
4. Type `print(first_doc_line(add_tax))`. You must see your own first line of the docstring.
5. Type `print(first_doc_line(len))`. You must see `Return the number of items in a container.`.

### Step 7: A real problem, from an empty space
New idea: you write the whole function, also the `def` line. The file gives you no start.

You report the share of short stays for each site, and for all sites together. The data is invented.

The input `sites` is a dict. Each key is a site name. Each value is a list of minutes.

Return a list of text, one line for each site, in the order of the names.

A line looks like `A: 66.7% (2 of 3)`. A stay of `limit` minutes or less is short.

A site with no values gives `C: no patients`.

The last line is for `ALL`. Add up the counts of all sites. Do not average the percents.

Write a second function of your own for the line, and call it.

| Input | You must return |
|---|---|
| `{"B": [100, 300], "A": [10, 20, 500], "C": []}` | `["A: 66.7% (2 of 3)", "B: 50.0% (1 of 2)", "C: no patients", "ALL: 60.0% (3 of 5)"]` |

Fill the card in `work.py` before you write code. Write each answer on the same line as its label.

| Card line | Question that you answer |
|---|---|
| Understand | What goes in, what comes out, and which value can cause trouble? |
| Plan | Which small steps do you take, in plain words? |
| Carry out | What did you see when you ran each step? |
| Look back | How do you know that it is right? What do you do differently next time? |

Write the last two lines after your code runs. The function name and inputs are `site_report(sites, limit=240)`.

Do not ask an AI tool for this code. You can ask it to explain an error message.

Decide first what your second function receives. A good choice is a name, a count of short stays and a total.

1. Write the card lines `Understand` and `Plan`.
2. Write your function under the card.
3. Restart Python. Type `from work import *`.
4. Type `print(site_report({"B": [100, 300], "A": [10, 20, 500], "C": []}))`. You must see `['A: 66.7% (2 of 3)', 'B: 50.0% (1 of 2)', 'C: no patients', 'ALL: 60.0% (3 of 5)']`.
5. Write the card lines `Carry out` and `Look back`.

If you are stuck for 10 minutes, make the input smaller. Print the value after each line.

## Explain it back
At the bottom of `work.py`, write 3 to 5 sentences after `# EXPLAIN:` in your own words. Start each line with `#`. Answer these three questions. Write at least 40 words.

1. Why is it bad when a function prints the value that it must return?
2. Why do you use `None` and not `[]` as a default value for a list?
3. What happens to a name that you make inside a function?

## Check
Type `python go.py check` in a black window that is open in the course folder (the folder with `go.py`).
The checker calls each function, tests that your functions do not print, and reads your docstrings. Read the first message only.
