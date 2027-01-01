# 001 [WORK] Select and where: read rows from a table
Part: SQL basics
Where: WORK (SQL Server 2017, temporary tables only)
Time: 2 to 3 blocks of 33:33 (an estimate, not measured)

## Goal
Read data from a table. Choose the columns you want. Keep only the rows that match a rule.

## Look first
**Before this lesson:** do lesson 000. It installs the tools and gives you a first green tick.

SQL is the language that you use to ask a database questions. SSMS is the program where you type SQL.

1. Open SSMS and connect to your SQL Server.
2. Press Ctrl and O. Open the file `work.sql` of this lesson.
3. Select the SETUP block at the top with the mouse. It ends at `-- SETUP-END`.
4. Press F5. F5 means "run the selected text".

The Messages tab must show no red text. The SETUP block makes two practice tables, `#Customers` and `#Orders`.
A name that starts with `#` is a temporary table. SQL Server deletes it when you close the window.

Now type this line at the bottom of the window. Select it and press F5.

```sql
SELECT COUNT(*) FROM #Orders;
```

You must see 100000. That is your first query. `COUNT(*)` counts rows.

A table holds data in rows and columns. A row is one record, for example one order. A column is one kind of fact, for example the amount.

| OrderID | CustomerID | Amount |
|---|---|---|
| 1 | 1920 | 5.37 |
| 2 | 1839 | 5.74 |

| Table | Columns |
|---|---|
| `#Customers` | CustomerID, Country, SignupDate |
| `#Orders` | OrderID, CustomerID, OrderDate, Status, Amount |

End every statement with a semicolon. A line that starts with two dashes is a comment. SQL Server ignores it.

**Save your file with Ctrl and S.** The checker reads the saved file. It does not see unsaved text.

## Build
You can stop after any step. Save with Ctrl and S, and continue in the next block.

Write all your code under the line `-- YOUR CODE STARTS HERE` in `work.sql`. Keep the `-- Step N` lines. Write your query under each one.

The last `SELECT` under a step is the answer that the checker reads.

SQL Server does not promise a row order. Your first rows can differ from the rows in this lesson. The next lesson teaches `ORDER BY`.

### Step 1: Read a whole table
New idea: `SELECT` says "show me". `FROM` names the table. The star `*` means all columns. Study this small example first.

```sql
SELECT * FROM (VALUES (1, 'Ann', 70), (2, 'Raj', 90), (3, 'Eve', 80)) AS t(ID, Name, Score);
```

`VALUES` builds a tiny table inside the query. `AS t(ID, Name, Score)` gives the table a name and gives each column a name.
You must see 3 rows and 3 columns: ID, Name and Score.

1. Write a query that shows all columns of `#Customers`.
2. Run it. You must see 2000 rows and 3 columns: CustomerID, Country and SignupDate.
3. Look at the Messages tab. It says (2000 rows affected).

If you see `Invalid object name '#Customers'` (error 208), SQL Server cannot find the table. You did not run the SETUP block, or you opened a new query window. Run the SETUP block again.

### Step 2: Choose columns
New idea: write the column names after `SELECT`, with a comma between them. The result has only these columns, in this order.

```sql
SELECT Name, Score FROM (VALUES (1, 'Ann', 70), (2, 'Raj', 90), (3, 'Eve', 80)) AS t(ID, Name, Score);
```

You must see 3 rows and 2 columns: Name and Score.

1. Write a query on `#Orders`. Show `OrderID`, `CustomerID` and `Amount`.
2. Run it. You must see 100000 rows and 3 columns.

If you see `Invalid column name 'Amout'` (error 207), the column name has a spelling mistake. Compare it with the column list in Look first.
If you see `Incorrect syntax near the keyword 'FROM'` (error 156), look for a comma after the last column.

### Step 3: Keep some rows with WHERE
New idea: `WHERE` keeps only the rows where the condition is true. The comparison signs are `=`, `<>` (not equal), `<`, `>`, `<=` and `>=`.
A number has no quotes. Text has single quotes. A date has single quotes and the form `'2025-01-01'`. Study these examples.

```sql
SELECT Name, Score FROM (VALUES (1, 'Ann', 70), (2, 'Raj', 90), (3, 'Eve', 80)) AS t(ID, Name, Score) WHERE Score > 75;
SELECT COUNT(*) FROM #Orders WHERE CustomerID = 1;
SELECT COUNT(*) FROM #Orders WHERE OrderDate >= '2025-01-01';
```

You must see Raj and Eve. Then you must see 50. Then you must see 49859.

1. Write a query on `#Orders`. Show `OrderID`, `Status` and `Amount`.
2. Add a `WHERE` that keeps only the orders with the Status `'returned'`.
3. Run it. You must see 10000 rows.

If you forget the quotes, SQL Server reads `returned` as a column name. You see `Invalid column name 'returned'` (error 207). Add the single quotes.

If you see 0 rows, check the spelling of the text. Write the text exactly as it is in the table.

A date that does not exist, such as `'2025-13-01'`, gives error 241. The message is `Conversion failed when converting date and/or time from character string.` SQL Server cannot read your text as a date.

### Step 4: Combine rules with AND, OR and brackets
New idea: `AND` needs both rules to be true. `OR` needs one rule to be true. `AND` runs before `OR`, so you must use brackets. Run these two queries and compare.

```sql
SELECT COUNT(*) FROM #Orders WHERE Status = 'returned' OR Status = 'cancelled' AND Amount > 400;
SELECT COUNT(*) FROM #Orders WHERE (Status = 'returned' OR Status = 'cancelled') AND Amount > 400;
```

You must see 12098 and then 4198. The brackets change the answer.

1. Write a query on `#Orders`. Show `OrderID`, `Status` and `Amount`.
2. Keep the orders with the Status `'returned'` or `'cancelled'`. Use brackets.
3. Also keep only the orders with an `Amount` over 400.
4. Run it. You must see 4198 rows.

### Step 5: A range with BETWEEN
New idea: `BETWEEN 400 AND 450` keeps the values from 400 to 450. It includes 400 and it includes 450.

```sql
SELECT Name, Score FROM (VALUES (1, 'Ann', 70), (2, 'Raj', 90), (3, 'Eve', 80)) AS t(ID, Name, Score) WHERE Score BETWEEN 70 AND 80;
```

You must see Ann and Eve. Ann has 70 and the range includes it.

1. Write a query on `#Orders`. Show `OrderID`, `Status` and `Amount`.
2. Keep only the orders with an `Amount` from 400 to 450. Use `BETWEEN`.
3. Run it. You must see 10002 rows.

### Step 6: A list of values with IN
New idea: `IN ('returned', 'cancelled')` is a short way to write two `OR` rules for one column. You do not need brackets.

```sql
SELECT Name, Score FROM (VALUES (1, 'Ann', 70), (2, 'Raj', 90), (3, 'Eve', 80)) AS t(ID, Name, Score) WHERE Name IN ('Ann', 'Eve');
```

You must see Ann and Eve.

1. Write a query on `#Orders`. Show `OrderID`, `Status` and `Amount`.
2. Keep the orders with the Status `'returned'` or `'cancelled'`. Use `IN`.
3. Also keep only the orders with an `Amount` from 400 to 450.
4. Run it. You must see 2002 rows.

### Step 7: Make a new column with a calculation
New idea: you can calculate in the `SELECT` list. `AS` gives the new column a name. Without `AS`, SSMS shows `(No column name)`.

```sql
SELECT Name, Score + 5 AS BonusScore FROM (VALUES (1, 'Ann', 70), (2, 'Raj', 90), (3, 'Eve', 80)) AS t(ID, Name, Score);
SELECT OrderID, Amount, Amount * 1.2 AS AmountWithTax FROM #Orders WHERE OrderID = 1;
```

You must see BonusScore 75, 95 and 85. Then you must see AmountWithTax 6.444.

1. Write a query on `#Orders` for `CustomerID = 1`.
2. Show `OrderID`, `Amount` and `Amount * 1.2` with the name `AmountWithTax`.
3. Run it. You must see 50 rows. The row with OrderID 2000 has Amount 245 and AmountWithTax 294.

### Step 8: Your problem, from a blank space
This step has no instructions for the code. It is normal to feel stuck. Use the card.

New idea: `INTO #Answer` saves a result in a temporary table. Then a test can read it. Study this example.

```sql
DROP TABLE IF EXISTS #Tiny;
SELECT Name
INTO #Tiny
FROM (VALUES ('Ann', 70), ('Raj', 90)) AS t(Name, Score)
WHERE Score > 80;
SELECT * FROM #Tiny;
```

You must see 1 row: Raj. Write `DROP TABLE IF EXISTS` first, so that you can run the code again.

**The request:** The finance team wants the cancelled orders that are worth more than 450.

Save the result in `#Answer` with the columns `OrderID`, `OrderDate`, `Amount`. Start with `DROP TABLE IF EXISTS #Answer;`.
You must see 1098 rows in `SELECT COUNT(*) FROM #Answer;`.

Fill the four card lines in `work.sql` before and after you write the code.

| Card line | Write |
|---|---|
| understand | What is one row of the result? Which columns? |
| plan | The small steps, in plain words. No code. |
| carry out | What you ran, and the row count that you saw. |
| look back | One check that shows the result is right. |

If you are stuck, do this in order.

1. Write the `SELECT` for one table with no filter. Run it.
2. Add ONE part. Run it again.
3. Find the step above that teaches the part you need.

## Explain it back
At the bottom of `work.sql`, write 2 to 4 sentences after `-- EXPLAIN:` in your own words. Answer these two questions. Write at least 25 words.

1. Why does `'returned'` need quotes, but the column name `Status` does not?
2. Why does Step 4 give 12098 rows without brackets and 4198 rows with brackets?

## Check
Type `python go.py check` in the black window. The checker runs your file on a test copy of the data.
This checker is for practice only. It uses DuckDB, not SQL Server. It can accept code that SQL Server rejects.

The lesson passes only when `selftest.sql` shows `LESSON PASSED` on SQL Server.

1. Open a NEW query window in SSMS. Open `selftest.sql` in it.
2. In `work.sql`, copy everything under the line `-- YOUR CODE STARTS HERE`.
3. Paste it between the lines `-- PASTE START` and `-- PASTE END`.
4. Press F5. Look at the LAST two grids.

`FAIL` or `NOT RUN` tells you what to fix. A red error message is also useful. Read its first line.
