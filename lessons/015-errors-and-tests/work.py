"""Lesson 015: errors and tests.  (Python 3.9 or newer, standard library only.)

BRIEF
Read README.md first. Do not edit parse_price and total_price. They are the code that you study in Step 1.
Replace the line "raise NotImplementedError" in each function. In Step 1 you replace the word None.
In Step 4 you write your own test functions at the bottom of this file.
"""


def parse_price(text):
    """PROVIDED. Do not edit. Turn text such as "$3.50" into the float 3.5."""
    return float(text.replace("$", ""))


def total_price(texts):
    """PROVIDED. Do not edit. Add up a list of price texts."""
    total = 0
    for text in texts:
        total += parse_price(text)
    return total


# YOUR CODE STARTS HERE

# Step 1. Run total_price(["$3.50", "$2.00", "oops"]) and read the traceback from the bottom.
# Replace each None with text in quotes.
ERROR_TYPE = None        # the name of the error, for example "KeyError"
ERROR_FUNCTION = None    # the name of the function in which the error happened (the last "in" line)
CALLED_BY = None         # the name of the function that called that function
BAD_VALUE = None         # the text from the list that caused the error


# Step 2. Return int(text). If the text is not a whole number, return the default. Catch ValueError only.
def safe_int(text, default=0):
    raise NotImplementedError('NOT WRITTEN YET: safe_int')


# Step 2. Return a list with the price of each text. Skip the texts that are not a price. Use parse_price.
def parse_prices(texts):
    raise NotImplementedError('NOT WRITTEN YET: parse_prices')


# Step 3. Return part / whole * 100, rounded to 1 decimal. If whole is 0, raise ValueError("whole must not be 0").
def percent(part, whole):
    raise NotImplementedError('NOT WRITTEN YET: percent')


# Step 3. Return the age. If age is not an int, raise TypeError("age must be a whole number").
# If age is below 0 or above 120, raise ValueError("age must be between 0 and 120").
def check_age(age):
    raise NotImplementedError('NOT WRITTEN YET: check_age')


# Step 4. Return value, but not below low and not above high. clamp(15, 0, 10) gives 10.
def clamp(value, low, high):
    raise NotImplementedError('NOT WRITTEN YET: clamp')


# Step 4. Write 3 test functions here. Each name starts with test_ and each has an assert line that calls clamp.
# Test 1: a value below the range. Test 2: a value above the range. Test 3: a value inside the range.


# Step 5. A real problem. Read Step 5 in the README. Fill the card. Then write load_minutes(texts) yourself, with its def line.
# CARD
# Understand:
# Plan:
# Carry out:
# Look back:


# EXPLAIN: (Write 3 to 5 sentences here. The README has the three questions. Keep each line as a # comment.)
