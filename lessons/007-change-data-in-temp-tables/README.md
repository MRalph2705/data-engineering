# 007 [WORK] Change data in temp tables: SELECT INTO, INSERT, UPDATE and DELETE
Part: SQL basics
Where: WORK (SQL Server 2017, temporary tables only)
Time: 2 to 3 blocks of 33:33 (an estimate, not measured)

## Goal
Copy a table. Add, change and delete rows in the copy. Use the safety rule so that you never change the wrong rows.

## Look first
So far you only read data. Now you change data. A change is dangerous, because SQL Server does not ask "are you sure?". You cannot press undo.

This lesson has one safety rule. Write it on paper and keep it next to your keyboard.

| Safety rule |
|---|
| 1. Change only a copy of the data. In this lesson the copy is `#MyOrders`. Never change `#Orders`. |
| 2. Before an `UPDATE` or a `DELETE`, run a `SELECT COUNT(*)` with the same `WHERE`. |
| 3. After the change, the Messages tab must show the same number, for example (500 rows affected). |

Run the SETUP block. Then run the query below.

```sql
SELECT COUNT(*) FROM #Orders WHERE CustomerID <= 100;
```

You must see 5000. This is the number of rows that you copy in Step 1.

## Build
You can stop after any step. Save with Ctrl and S, and continue in the next block.

Write all your code under the line `-- YOUR CODE STARTS HERE` in `work.sql`. Keep the `-- Step N` lines. Write your query under each one.

The last `SELECT` under a step is the answer that the checker reads. End each step with a `SELECT COUNT(*)` that proves the change.

Start Step 1 with `DROP TABLE IF EXISTS #MyOrders;`. Then you can run the whole file again and again.

### Step 1: Copy a table with SELECT INTO
New idea: `SELECT ... INTO #NewTable FROM ...` makes a new temporary table from the result of a query. Study this small example.

```sql
DROP TABLE IF EXISTS #Tiny;
SELECT * INTO #Tiny FROM (VALUES (1, 'Ann', 'open'), (2, 'Raj', 'open'), (3, 'Eve', 'closed')) AS t(ID, Name, State);
SELECT * FROM #Tiny;
```

You must see 3 rows. The Messages tab says (3 rows affected).

1. Write `DROP TABLE IF EXISTS #MyOrders;`.
2. Write a query that copies all columns of `#Orders` for `CustomerID <= 100` into `#MyOrders`.
3. Write `SELECT COUNT(*) AS RowsNow FROM #MyOrders;`.
4. Run it. You must see 5000.

If you run `SELECT INTO` twice, you see error 2714: `There is already an object named '#MyOrders' in the database.` The `DROP TABLE IF EXISTS` line at the top prevents this error.

### Step 2: Add rows with INSERT
New idea: `INSERT INTO table (columns) VALUES (values)` adds one row. `INSERT INTO table (columns) SELECT ...` adds all rows of a query. The columns and the values must match in number and in order.

```sql
INSERT INTO #Tiny (ID, Name, State) VALUES (4, 'Tom', 'open');
SELECT COUNT(*) AS RowsNow FROM #Tiny;
```

You must see 4.

1. Add one row to `#MyOrders` with `VALUES`. Use OrderID 900001, CustomerID 101, date `'2025-06-01'`, Status `'shipped'` and Amount 99.50.
2. Add the 50 orders of customer 101 from `#Orders`. Use `OrderID + 1000000` as the new OrderID. The new IDs do not clash with the old IDs.
3. Write `SELECT COUNT(*) AS RowsNow FROM #MyOrders;`.
4. Run it. You must see 5051. This is 5000 plus 1 plus 50.

If the column list and the value list have different lengths, you see error 109 or error 110. One message is `There are more columns in the INSERT statement than values specified in the VALUES clause.`
An `INSERT` with no column list and the wrong number of values gives error 213: `Column name or number of supplied values does not match table definition.` Always write the column list.

### Step 3: Change rows with UPDATE
New idea: `UPDATE table SET column = value WHERE rule` changes the rows that match the rule. If you forget the `WHERE`, `UPDATE` changes every row. Run this on the small table and look.

```sql
DROP TABLE IF EXISTS #Tiny;
SELECT * INTO #Tiny FROM (VALUES (1, 'Ann', 'open'), (2, 'Raj', 'open'), (3, 'Eve', 'closed')) AS t(ID, Name, State);
SELECT COUNT(*) AS WillChange FROM #Tiny WHERE Name = 'Raj';
UPDATE #Tiny SET State = 'closed' WHERE Name = 'Raj';
SELECT * FROM #Tiny;
UPDATE #Tiny SET State = 'closed';
SELECT * FROM #Tiny;
```

You must see WillChange 1. After the first `UPDATE`, Raj has the State closed and Ann has the State open. After the second `UPDATE` with no `WHERE`, all 3 rows have the State closed.

1. Run `SELECT COUNT(*) AS WillChange` on `#MyOrders` where `CustomerID <= 100` and `Status = 'returned'`. You must see 500.
2. Write an `UPDATE` with the same `WHERE`. Set `Status` to `'refunded'`.
3. Check the Messages tab. It must say (500 rows affected).
4. Write `SELECT COUNT(*) AS Refunded FROM #MyOrders WHERE Status = 'refunded';`. You must see 500.

If the `SELECT` says 500 but the Messages tab says a different number, stop. Your two `WHERE` parts are not the same. If the Messages tab says (0 rows affected), the `WHERE` matched nothing. Check the spelling of the text.

### Step 4: Remove rows with DELETE
New idea: `DELETE FROM table WHERE rule` removes the rows that match the rule. Without a `WHERE`, `DELETE` removes every row. The table stays, but it is empty.

```sql
DROP TABLE IF EXISTS #Tiny;
SELECT * INTO #Tiny FROM (VALUES (1, 'Ann', 'open'), (2, 'Raj', 'open'), (3, 'Eve', 'closed')) AS t(ID, Name, State);
DELETE FROM #Tiny WHERE State = 'closed';
SELECT COUNT(*) AS RowsNow FROM #Tiny;
```

You must see 2.

1. Run `SELECT COUNT(*) AS WillDelete` on `#MyOrders` where `Status = 'cancelled'`. You must see 550.
2. Write a `DELETE` with the same `WHERE`. The Messages tab must say (550 rows affected).
3. Write `SELECT COUNT(*) AS RowsNow FROM #MyOrders;`.
4. Run it. You must see 4501.

### Step 5: Change a value with a calculation and prove it
New idea: `SET` can use the old value. `SET Amount = Amount * 1.10` raises the amount by 10 percent. You can prove a change when you compare the copy with the original table.

1. Run `SELECT COUNT(*)` on `#MyOrders` where `Status = 'shipped'` and `CustomerID <= 10`. You must see 400.
2. Write an `UPDATE` with the same `WHERE`. Set `Amount = Amount * 1.10`.
3. Join `#MyOrders AS m` to `#Orders AS o` on `o.OrderID = m.OrderID`. Keep the rows where `m.Amount <> o.Amount`.
4. Show `COUNT(*)` as `Changed`. Run it. You must see 400.

`#Orders` is not changed. Run `SELECT COUNT(*) FROM #Orders;` to see 100000.

### Step 6: Your problem, from a blank space
This step has no instructions for the code. It is normal to feel stuck. Use the card.

**The request:** Make a work copy of the orders of customers 1 to 20. In the copy, mark orders over 400 as review. Then remove the cancelled orders from the copy. Do the steps in this order. An order that you marked as review is no longer cancelled.

Save the result in `#Answer` with the columns `OrderID`, `CustomerID`, `Status`, `Amount`. Start with `DROP TABLE IF EXISTS #Answer;`.
You must see 920 rows in `SELECT COUNT(*) FROM #Answer;`.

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

1. Why do you run a `SELECT` with the same `WHERE` before an `UPDATE` or a `DELETE`?
2. What happens if you run an `UPDATE` with no `WHERE`?

## Check
Type `python go.py check` in the black window. The checker runs your file on a test copy of the data.
This checker is for practice only. It uses DuckDB, not SQL Server. It can accept code that SQL Server rejects.

The lesson passes only when `selftest.sql` shows `LESSON PASSED` on SQL Server.

1. Open a NEW query window in SSMS. Open `selftest.sql` in it.
2. In `work.sql`, copy everything under the line `-- YOUR CODE STARTS HERE`.
3. Paste it between the lines `-- PASTE START` and `-- PASTE END`.
4. Press F5. Look at the LAST two grids.

`FAIL` or `NOT RUN` tells you what to fix. A red error message is also useful. Read its first line.
