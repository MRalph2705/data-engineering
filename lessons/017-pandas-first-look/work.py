"""Lesson 017: pandas first look.  (Python 3.9 or newer. Needs pandas: pip install pandas)

BRIEF
Read README.md first. Replace the line "raise NotImplementedError" in each function.
Each function receives a pandas DataFrame (a table) and returns a DataFrame. Do not print inside the functions.
Do not change a DataFrame that you receive. Make a copy first.
"""
import io

import pandas as pd

ORDERS_CSV = """order_id,customer,region,quantity,price
1,ann,north,2,3.50
2,raj,south,1,10.00
3,ann,north,5,1.20
4,eve,east,3,2.00
5,raj,south,2,0.99
6,bo,north,4,2.50
7,eve,east,1,10.00
8,cy,west,6,0.50
"""

CUSTOMERS_CSV = """customer,tier
ann,gold
raj,silver
eve,gold
bo,bronze
"""

# YOUR CODE STARTS HERE

# Step 1. Return a DataFrame that pandas reads from the csv text. Use pd.read_csv with io.StringIO(text).
def load_table(text):
    raise NotImplementedError('NOT WRITTEN YET: load_table')


# Step 2. Return only the columns customer and quantity (in this order).
def names_and_quantity(df):
    raise NotImplementedError('NOT WRITTEN YET: names_and_quantity')


# Step 2. Return a COPY of the table with a new column "total" that is quantity * price. The table that you receive must stay the same.
def with_total(df):
    raise NotImplementedError('NOT WRITTEN YET: with_total')


# Step 2. The table has a total column. Return only the rows of this region with a total of at least "minimum".
# Use & between the two conditions and put each condition in round brackets.
def big_in_region(df, region, minimum):
    raise NotImplementedError('NOT WRITTEN YET: big_in_region')


# Step 3. The table has a total column. Return a table with two columns, region and total: the sum of total for each region.
# Use groupby with as_index=False. The rows are in alphabetical order of region.
def total_by_region(df):
    raise NotImplementedError('NOT WRITTEN YET: total_by_region')


# Step 3. Return a table with two columns, customer and orders: the number of rows for each customer.
def count_by_customer(df):
    raise NotImplementedError('NOT WRITTEN YET: count_by_customer')


# Step 4. Return the orders with the tier of each customer. Use merge on the column customer. Keep ALL orders (how="left").
def add_tier(orders, customers):
    raise NotImplementedError('NOT WRITTEN YET: add_tier')


# Step 5. Return a DataFrame with n rows and the 3 columns a, b and c. Each column holds the numbers 0 to n-1 as int64.
def make_numbers(n):
    raise NotImplementedError('NOT WRITTEN YET: make_numbers')


# Step 5. Return how many bytes one row uses. Use df.memory_usage(index=False).sum() divided by the number of rows.
def bytes_per_row(df):
    raise NotImplementedError('NOT WRITTEN YET: bytes_per_row')


# Step 5. Return how many gigabytes (1 gigabyte = 1e9 bytes) "rows" rows need when each row uses "bytes_each" bytes.
def gigabytes_for(rows, bytes_each):
    raise NotImplementedError('NOT WRITTEN YET: gigabytes_for')


# Step 6. A real problem. Read Step 6 in the README. Fill the card. Then write monthly_performance(df) yourself, with its def line.
# CARD
# Understand:
# Plan:
# Carry out:
# Look back:


# EXPLAIN: (Write 3 to 5 sentences here. The README has the three questions. Keep each line as a # comment.)
