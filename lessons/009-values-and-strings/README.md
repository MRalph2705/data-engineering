# 009 Values and strings: numbers and text
Part: Python basics
Where: WORK (Python 3.9 or newer, standard library only)
Time: 2 to 3 blocks of 33:33 (an estimate, not timed with students)

## Warm-up (from memory)
Use 10 minutes at most. A warm-up that fails is useful. It shows you what to learn again.

1. Open an empty query window.
2. Write the last query of lesson 001 again. Do not look at your old file.
3. Run it. Then compare it with your old file.

## Goal
Use numbers and text in Python. You learn the types `int`, `float` and `str`, f-strings, slices, and the string methods `.strip` and `.split`.
Data engineers clean text and do arithmetic all day. You need these tools first.

## Look first
Python is a program that reads your instructions and does them. You talk to it in a black window. A black window is a program where you type commands.

1. Open a black window. On Windows, search for "Command Prompt". On a Mac, open "Terminal".
2. Type `cd lessons/009-values-and-strings` and press Enter. The command `cd` means change directory. A directory is a folder.
3. Type `python --version` (Windows: `py --version`) and press Enter. You must see 3.9 or a higher number.
4. Type `python` (Windows: `py`) and press Enter. You must see the prompt `>>>`. Python waits for you at this prompt.
5. Type `print(len("data engineer"))` and press Enter. You must see `13`.

The word `print` shows a value on the screen. The word `len` gives the number of characters. The text in quotes is a value of the type `str`. A `str` (string) is text.
Type `exit()` to leave Python.

You write your answers in `work.py`. To check them, open a second black window in the course folder (the folder with `go.py`). Type `python go.py check` there.
Keep the first window open for your experiments.

## Build
Write all your code in `work.py`, under the line `# YOUR CODE STARTS HERE`. Each task is a function with a name, for example `line_total`.
The file gives you the first line of each function. You replace the line that starts with `raise` by your own lines.

### Step 1: A first function
New idea: a function is a named block of code. The word `def` starts it. The word `return` gives the answer back. Study this function.

```python
def double(number):
    return number * 2

print(double(4))
```

You must see `8`. The name `number` is a parameter. A parameter is a name for a value that the function receives. The four spaces before `return` are the indent. Python needs them.

1. Open `work.py`. Find `line_total`. Delete the line that starts with `raise`.
2. Write the line `    return price * quantity` in its place. Start with 4 spaces.
3. Start Python in the first window. Type `from work import *`. This loads your functions.
4. Type `print(line_total(2.5, 4))`. You must see `10.0`.

When you change `work.py`, type `exit()` and start Python again. Python does not read your file a second time.

Error messages that you meet in this step:

| Python says | It means | What to do |
|---|---|---|
| `NotImplementedError: NOT WRITTEN YET: line_total` | The function is still empty | Write the function body |
| `IndentationError: expected an indented block after function definition on line 1` | The line after `def` has no indent | Add 4 spaces before it |
| `NameError: name 'pric' is not defined` | You typed a name that does not exist | Check the spelling |
| `TypeError: f() missing 1 required positional argument: 'b'` | You gave fewer values than the function needs | Give all the values |

If you forget `return`, the function gives back `None`. This means no value. Then `print(line_total(2.5, 4))` shows `None`.
The text of an error can differ a little in your version of Python. The name before the colon is the same.

### Step 2: Floats and round
New idea: a number without a decimal point is an `int` (whole number). A number with a decimal point is a `float`. A float is not always exact. The function `round(number, 2)` rounds a number to 2 decimals. Study these lines at the `>>>` prompt.

```python
print(type(5))
print(type(2.5))
print(0.1 + 0.2)
print(round(0.1 + 0.2, 2))
print(round(2.675, 2))
```

You must see `<class 'int'>`, `<class 'float'>`, `0.30000000000000004`, `0.3` and `2.67`.
The last line shows that floats can surprise you. The computer keeps the float `2.675` as a number a little below 2.675. So `round` gives `2.67` and not `2.68`.

1. Write `add_money` in `work.py`. Return `round(a + b, 2)`.
2. Restart Python. Type `from work import *`.
3. Type `print(add_money(0.1, 0.2))`. You must see `0.3`.
4. Type `print(add_money(1.25, 2.5))`. You must see `3.75`.

### Step 3: Whole boxes and what is left
New idea: the operator `/` always gives a float. The operator `//` divides and drops the decimals. The operator `%` gives the remainder. Study these lines.

```python
print(7 / 2)
print(25 // 10)
print(25 % 10)
```

You must see `3.5`, then `2` and then `5`. You can fill 2 boxes of 10 items. Then 5 items stay outside the boxes. Data engineers use this idea to split data into batches.

1. Write `whole_boxes(items, box_size)`. Return the number of full boxes. Use `//`.
2. Write `left_over(items, box_size)`. Return the number of items that stay outside. Use `%`.
3. Restart Python. Type `from work import *`.
4. Type `print(whole_boxes(25, 10), left_over(25, 10))`. You must see `2 5`.
5. Type `print(whole_boxes(7, 10), left_over(7, 10))`. You must see `0 7`. No full box exists.

### Step 4: Text and f-strings
New idea: you cannot add text and a number. An f-string puts values inside text. Study these lines.

```python
print("tea" + "pot")
name = "Tea"
print(f"{name} x 3")
print(f"{12.5:.2f}")
```

You must see `teapot`, then `Tea x 3`, then `12.50`. The letter `f` before the quote makes an f-string. Python replaces `{name}` with the value of `name`.
The part `:.2f` after a value means: show a float with 2 decimals.

Now study the error. Type `"5" + 3` at the prompt. You must see the last line `TypeError: can only concatenate str (not "int") to str`.
In plain words: the `5` in quotes is text, and 3 is a number. Python does not guess. Use an f-string.

1. Write `receipt_line(name, quantity, price)`. Return an f-string like `Tea x 3 = 10.50`.
2. Calculate the total as `quantity * price` inside the braces. Add `:.2f` to show 2 decimals.
3. Restart Python. Type `from work import *`.
4. Type `print(receipt_line("Tea", 3, 3.5))`. You must see `Tea x 3 = 10.50`.
5. Type `print(receipt_line("Cake", 1, 2))`. You must see `Cake x 1 = 2.00`.

### Step 5: Pieces of text
New idea: each character of a `str` has an index (its place number). The first place is 0, not 1. A slice `text[start:end]` cuts a piece of text. The piece stops before `end`.
Study these lines.

```python
code = "ORD-2024-0017"
print(code[0])
print(code[4])
print(code[0:3])
print(code[4:8])
print(code[-4:])
print(len(code))
```

You must see `O`, `2`, `ORD`, `2024`, `0017` and `13`. A negative index counts from the end. So `code[-4:]` gives the last 4 characters.

1. Write `order_year(order_code)`. Return the 4 characters of the year. Use a slice.
2. Write `last_four(order_code)`. Use a negative index.
3. Write `code_length(order_code)`. Use `len`.
4. Restart Python. Type `from work import *`.
5. Type `print(order_year("ORD-2024-0017"), last_four("ORD-2024-0017"), code_length("ORD-2024-0017"))`. You must see `2024 0017 13`.

Two errors belong to this step. The message `IndexError: string index out of range` means the place number is too big. Try `code[99]` to see it.
The message `TypeError: 'str' object does not support item assignment` means you tried `code[0] = "X"`. A `str` cannot change. You must make a new one.

### Step 6: Clean text with methods
New idea: a method is a function that belongs to a value. You call it with a dot. The method `.strip()` removes the spaces at both ends.
The method `.title()` makes each word start with a capital letter.

The method `.split(",")` cuts text at each comma and gives a list. A list holds several values in order. The next lesson explains lists. Study these lines.

```python
s = "  london "
print(repr(s.strip()))
print(s.strip().title())
print(repr(s))
print("a, b ,c".split(","))
print(len("a, b ,c".split(",")))
```

You must see `'london'`, `London`, `'  london '`, `['a', ' b ', 'c']` and `3`. The function `repr` shows text with quotes, so you can see the spaces.
The third line shows that `s.strip()` does not change `s`. A method gives back a new string. To keep it, write `s = s.strip()`.

1. Write `clean_city(raw)`. Strip the spaces, then use `.title()`. Return the new text.
2. Write `field_count(line)`. Return how many fields the text has when you split at the commas.
3. Write `get_field(line, position)`. Split the line, take the field at `position`, and strip it.
4. Restart Python. Type `from work import *`.
5. Type `print(clean_city("  london "), field_count("a, b ,c"), get_field("a, b ,c", 1))`. You must see `London 3 b`.

### Step 7: A real problem, from an empty space
New idea: you write the whole function, also the `def` line. The file gives you no start.

A ward list arrives as untidy text. Each text holds a site name, the sign `|` and a date.

Take one text, for example `"  north east |2024-03-07 "`.

Return the site name, then the year in round brackets. Each word of the name starts with a capital letter.

| Input | You must return |
|---|---|
| `"  north east \|2024-03-07 "` | `"North East (2024)"` |
| `"leeds\|2025-11-30"` | `"Leeds (2025)"` |

Fill the card in `work.py` before you write code. Write each answer on the same line as its label.

| Card line | Question that you answer |
|---|---|
| Understand | What goes in, what comes out, and which value can cause trouble? |
| Plan | Which small steps do you take, in plain words? |
| Carry out | What did you see when you ran each step? |
| Look back | How do you know that it is right? What do you do differently next time? |

Write the last two lines after your code runs. The function name and inputs are `site_label(raw)`.

Do not ask an AI tool for this code. You can ask it to explain an error message.

You know `split`, `strip`, `title`, a slice and an f-string. Nothing else is necessary.

1. Write the card lines `Understand` and `Plan`.
2. Write your function under the card.
3. Restart Python. Type `from work import *`.
4. Type `print(site_label("  north east |2024-03-07 "))`. You must see `North East (2024)`.
5. Write the card lines `Carry out` and `Look back`.

If you are stuck for 10 minutes, make the input smaller. Print the value after each line.

## Explain it back
At the bottom of `work.py`, write 3 to 5 sentences after `# EXPLAIN:` in your own words. Start each line with `#`. Answer these three questions. Write at least 40 words.

1. What is the difference between `/` and `//`?
2. Why does `"5" + 3` give an error? How do you fix it?
3. Why does `s.strip()` alone not change `s`?

## Check
Type `python go.py check` in the black window that is open in the course folder. The checker imports your `work.py` and calls each function with test values.
Read the first message only. Fix that one thing, then check again.
