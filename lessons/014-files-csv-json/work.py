"""Lesson 014: files, csv and json.  (Python 3.9 or newer, standard library only.)

BRIEF
Each task below is a function that gets a file path. Read README.md first.
Replace the line "raise NotImplementedError" in each function. Use "with open(...)" in each function that opens a file.
The checker makes its own files in a temporary folder. It does not use your files.
"""
import csv
import json

SAMPLE = "order_id,region,quantity,price\n1,north,2,3.50\n2,south,1,10.00\n3,north,5,1.20\n"


def make_sample_csv(path):
    """PROVIDED. Do not edit. Write a small sales file at the path, so you can try your code."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        f.write(SAMPLE)


# YOUR CODE STARTS HERE

# Step 1. Write each text of "lines" as one line in the file. End each line with a newline. Use mode "w" and encoding="utf-8".
def write_lines(path, lines):
    raise NotImplementedError('NOT WRITTEN YET: write_lines')


# Step 1. Return the lines of the file as a list of texts without the newline. Keep empty lines. Use encoding="utf-8".
def read_lines(path):
    raise NotImplementedError('NOT WRITTEN YET: read_lines')


# Step 1. Add one line at the end of the file. Use mode "a".
def append_line(path, line):
    raise NotImplementedError('NOT WRITTEN YET: append_line')


# Step 2. Read a csv file with the header order_id,region,quantity,price. Use csv.DictReader.
# Return a list of dicts. order_id and quantity must be int. price must be float. region stays text.
def read_sales(path):
    raise NotImplementedError('NOT WRITTEN YET: read_sales')


# Step 3. rows is the list that read_sales returns. Return a dict region -> sum of quantity * price, rounded to 2 decimals.
def total_by_region(rows):
    raise NotImplementedError('NOT WRITTEN YET: total_by_region')


# Step 3. Write the totals as a csv file with the header region,total. One row per region, sorted by region.
# Use csv.DictWriter and open the file with newline="".
def write_totals(path, totals):
    raise NotImplementedError('NOT WRITTEN YET: write_totals')


# Step 4. Write the data to the file as json.
def save_json(path, data):
    raise NotImplementedError('NOT WRITTEN YET: save_json')


# Step 4. Read the json file and return the data.
def load_json(path):
    raise NotImplementedError('NOT WRITTEN YET: load_json')


# Step 4. Read the sales csv file, calculate the totals by region and save them as a json file. Call your other functions.
def csv_to_json(csv_path, json_path):
    raise NotImplementedError('NOT WRITTEN YET: csv_to_json')


# Step 5. A real problem. Read Step 5 in the README. Fill the card. Then write split_rows(in_path, good_path, bad_path) yourself, with its def line.
# CARD
# Understand:
# Plan:
# Carry out:
# Look back:


# EXPLAIN: (Write 3 to 5 sentences here. The README has the three questions. Keep each line as a # comment.)
