"""Lesson 016: modules and environments.  (Python 3.9 or newer, standard library only.)

BRIEF
Read README.md first. Replace the line "raise NotImplementedError" in each function.
This file is also a module: other files can import it. Importing it must print nothing.
"""
# Write the import lines that you need here, at the top. Example: import math

# YOUR CODE STARTS HERE

# Step 1. Return the length of the long side of a right triangle with the sides a and b. Use math.hypot.
def hypotenuse(a, b):
    raise NotImplementedError('NOT WRITTEN YET: hypotenuse')


# Step 1. The dates are texts like "2024-01-01". Return how many days the end is after the start (a whole number).
# Use datetime.date.fromisoformat.
def days_between(start, end):
    raise NotImplementedError('NOT WRITTEN YET: days_between')


# Step 1. Return the word that appears most often in the text. Use lower case. Use collections.Counter.
# The checker uses texts with one winner.
def most_common_word(text):
    raise NotImplementedError('NOT WRITTEN YET: most_common_word')


# Step 2. Return a list of n dice rolls (whole numbers from 1 to 6). The same seed must give the same list.
# Use random.Random(seed) and its method randint.
def seeded_rolls(n, seed):
    raise NotImplementedError('NOT WRITTEN YET: seeded_rolls')


# Step 2. Return the name of the file without the folder and without the ending. "data/sales_2024.csv" gives "sales_2024".
# Use pathlib.Path.
def file_stem(path):
    raise NotImplementedError('NOT WRITTEN YET: file_stem')


# Step 3. Print the text "days: 31". Do not write the 31 yourself. Call days_between("2024-01-01", "2024-02-01").
def main():
    raise NotImplementedError('NOT WRITTEN YET: main')


# Step 3. Below main, write an if __name__ == "__main__": block that calls main().
# Then python work.py prints one line, and import work prints nothing.


# Step 4. Replace None with the text of a requirements file. Use a triple-quoted text.
# It needs: one comment line (starts with #), pandas at least 2.0, pytest at least 8.0, and requests with the exact version 2.31.0.
REQUIREMENTS = None


# Step 4. Write the REQUIREMENTS text to the file at "path".
def write_requirements(path):
    raise NotImplementedError('NOT WRITTEN YET: write_requirements')


# Step 5. Read the text of a requirements file. Return a dict: package name -> version rule as text.
# "pandas>=2.0" gives {"pandas": ">=2.0"}. A line with no rule gives "". Skip empty lines, comment lines and the part after #.
def parse_requirements(text):
    raise NotImplementedError('NOT WRITTEN YET: parse_requirements')


# Step 6. A real problem. Read Step 6 in the README. Fill the card. Then write over_target(referrals, today, target_weeks=18) yourself, with its def line.
# CARD
# Understand:
# Plan:
# Carry out:
# Look back:


# EXPLAIN: (Write 3 to 5 sentences here. The README has the three questions. Keep each line as a # comment.)
