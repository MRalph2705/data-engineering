# 003 [WORK] NULL: the value that means "unknown"
Part: SQL basics
Where: WORK (SQL Server 2017, temporary tables only)
Time: 2 to 3 blocks of 33:33 (an estimate, not measured)

## Goal
Find rows with a missing value. Count them correctly. Replace a missing value so a calculation still works.

## Look first
NULL means "no value" or "unknown". NULL is not zero and NULL is not an empty text. A missing phone number is a good example.
This lesson has one more table, `#Shipments`. One row is one parcel. An order can have no parcel, one parcel or two parcels.

| Column | Meaning |
|---|---|
| ShipmentID | The number of the parcel |
| OrderID | The order of the parcel |
| ShipDate | The date that the parcel left |
| Carrier | The delivery company, or NULL if unknown |
| ExtraFee | An extra charge, or NULL if unknown |

Open `work.sql` in SSMS. Select the SETUP block at the top and press F5. It builds `#Customers`, `#Orders` and `#Shipments`.
Highlight the query below and press F5.

```sql
SELECT COUNT(*) FROM #Shipments;
```

You must see 85000.

## Build
You can stop after any step. Save with Ctrl and S, and continue in the next block.

Write all your code under the line `-- YOUR CODE STARTS HERE` in `work.sql`. Keep the `-- Step N` lines. Write your query under each one.
The last `SELECT` under a step is the answer that the checker reads.

### Step 1: Find NULL with IS NULL
New idea: you cannot test NULL with `=`. The test `Score = NULL` is never true, so it returns no rows. Use `IS NULL`. Study this small example.

```sql
SELECT Name, Score FROM (VALUES ('Ann', 70), ('Raj', NULL), ('Eve', 80)) AS t(Name, Score) WHERE Score = NULL;
SELECT Name, Score FROM (VALUES ('Ann', 70), ('Raj', NULL), ('Eve', 80)) AS t(Name, Score) WHERE Score IS NULL;
```

You must see 0 rows with `= NULL`. You must see Raj with `IS NULL`.

1. Write a query on `#Shipments`. Show `ShipmentID`, `OrderID` and `Carrier`.
2. Keep only the rows where `Carrier IS NULL`.
3. Run it. You must see 26667 rows.

`IS NOT NULL` keeps the rows that have a value.

### Step 2: NULL and "not equal"
New idea: a comparison with NULL is neither true nor false. It is unknown. `WHERE` keeps only the rows where the test is true. So NULL rows disappear.

```sql
SELECT Name, Score FROM (VALUES ('Ann', 70), ('Raj', NULL), ('Eve', 80)) AS t(Name, Score) WHERE Score <> 70;
SELECT Name, Score FROM (VALUES ('Ann', 70), ('Raj', NULL), ('Eve', 80)) AS t(Name, Score) WHERE Score <> 70 OR Score IS NULL;
```

You must see Eve only. Then you must see Raj and Eve. Raj has an unknown score, so the first query loses him.

1. Write a query on `#Shipments`. Show `ShipmentID` and `Carrier`.
2. Keep the rows where the carrier is not `'DHL'`. Also keep the rows where the carrier is NULL.
3. Run it. You must see 58334 rows.

With only `Carrier <> 'DHL'` you see 31667 rows. The 26667 rows with a NULL carrier are lost.

### Step 3: Count with NULL
New idea: an aggregate function reads many rows and returns one value. `COUNT(*)` counts all rows. `COUNT(column)` counts only the rows where the column is not NULL. `SUM` also skips NULL.

```sql
SELECT COUNT(*) AS AllRows, COUNT(Score) AS WithScore, SUM(Score) AS Total
FROM (VALUES ('Ann', 70), ('Raj', NULL), ('Eve', 80)) AS t(Name, Score);
```

You must see AllRows 3, WithScore 2 and Total 150.

1. Write one query on `#Shipments` that returns one row.
2. Show `COUNT(*)` as `AllRows`, `COUNT(Carrier)` as `WithCarrier` and `COUNT(ExtraFee)` as `WithFee`.
3. Run it. You must see 85000, 58333 and 65000.

SQL Server can print a warning in the Messages tab: `Warning: Null value is eliminated by an aggregate or other SET operation.` The warning is not an error. It tells you that NULL rows did not count.

### Step 4: Replace NULL with COALESCE
New idea: a calculation with NULL gives NULL. `COALESCE(a, b, c)` gives the first value that is not NULL. Use `COALESCE(value, replacement)` to replace a NULL. SQL Server also has `ISNULL`. Do not use it for text. It keeps the type of its first argument and can cut your replacement text.

```sql
SELECT Name, Score + 5 AS Plus5, COALESCE(Score, 0) + 5 AS Fixed
FROM (VALUES ('Ann', 70), ('Raj', NULL), ('Eve', 80)) AS t(Name, Score);
```

You must see Plus5 75, NULL and 85. You must see Fixed 75, 5 and 85.

1. Write a query on `#Shipments` for `OrderID = 12`.
2. Show `ShipmentID` and the carrier. Use `COALESCE(Carrier, 'Unknown')` to show `'Unknown'` when the carrier is NULL. Name the column `Carrier`.
3. Also show `COALESCE(ExtraFee, 0) + 1` with the name `FeePlusOne`.
4. Run it. You must see 1 row: ShipmentID 120, Carrier Unknown and FeePlusOne 1.

### Step 5: NULL when you sort
New idea: SQL Server puts NULL first in a normal (`ASC`) sort. A `TOP` query on a column with NULL can return only NULL rows.

```sql
SELECT Name, Score FROM (VALUES ('Ann', 70), ('Raj', NULL), ('Eve', 80)) AS t(Name, Score) ORDER BY Score;
SELECT TOP 3 ShipmentID, ExtraFee FROM #Shipments ORDER BY ExtraFee, ShipmentID;
```

You must see Raj first, then Ann and Eve. Then you must see ShipmentID 40, 80 and 120, and all three fees are NULL.

1. Write a query on `#Shipments`. Show `ShipmentID` and `ExtraFee`.
2. Keep only the rows where `ExtraFee IS NOT NULL`.
3. Use `TOP 3`. Sort by `ExtraFee`, then by `ShipmentID`.
4. Run it. You must see ShipmentID 90, 180 and 270. Each fee is 0.

### Step 6: Your problem, from a blank space
This step has no instructions for the code. It is normal to feel stuck. Use the card.

**The request:** The warehouse wants every parcel that has no carrier or no fee. Show the word Unknown for a missing carrier and 0 for a missing fee.

Save the result in `#Answer` with the columns `ShipmentID`, `CarrierName`, `Fee`. Start with `DROP TABLE IF EXISTS #Answer;`.
You must see 40000 rows in `SELECT COUNT(*) FROM #Answer;`.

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

1. Why does `WHERE Carrier = NULL` return no rows?
2. Why is `COUNT(Carrier)` smaller than `COUNT(*)`?

## Check
Type `python go.py check` in the black window. The checker runs your file on a test copy of the data.
This checker is for practice only. It uses DuckDB, not SQL Server. It can accept code that SQL Server rejects.

The lesson passes only when `selftest.sql` shows `LESSON PASSED` on SQL Server.

1. Open a NEW query window in SSMS. Open `selftest.sql` in it.
2. In `work.sql`, copy everything under the line `-- YOUR CODE STARTS HERE`.
3. Paste it between the lines `-- PASTE START` and `-- PASTE END`.
4. Press F5. Look at the LAST two grids.

`FAIL` or `NOT RUN` tells you what to fix. A red error message is also useful. Read its first line.
