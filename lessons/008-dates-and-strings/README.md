# 008 [WORK] Dates and strings: DATEPART, DATEADD, LEFT, CHARINDEX, LIKE and TRY_CONVERT
Part: SQL basics
Where: WORK (SQL Server 2017, temporary tables only)
Time: 2 to 3 blocks of 33:33 (an estimate, not measured)

## Goal
Take a date apart and do date arithmetic. Cut and join text. Change a value from one data type to another without an error.

## Look first
A data type tells SQL Server what kind of value a column holds. A `DATE` column holds a calendar date. A `VARCHAR` column holds text. An `INT` column holds a whole number.
A string is a piece of text. This lesson uses `#Orders` for dates and a new table, `#Contacts`, for strings.

| Column of #Contacts | Meaning |
|---|---|
| CustomerID | The customer |
| FirstName, LastName | The name, in two columns |
| Email | The email address, in lower case |
| SignupText | The signup date, written as text. A few rows say `unknown` |

Run the SETUP block. Then run the query below.

```sql
SELECT MIN(OrderDate) AS FirstDay, MAX(OrderDate) AS LastDay FROM #Orders;
```

You must see 2024-01-01 and 2025-12-30.

## Build
You can stop after any step. Save with Ctrl and S, and continue in the next block.

Write all your code under the line `-- YOUR CODE STARTS HERE` in `work.sql`. Keep the `-- Step N` lines. Write your query under each one.
The last `SELECT` under a step is the answer that the checker reads.
This lesson does not use `FORMAT`. You build dates and text from small parts with the functions below.

### Step 1: Take a date apart with DATEPART
New idea: `DATEPART(part, date)` returns one part of a date as a number. The part can be `YEAR`, `MONTH`, `DAY` or `QUARTER`.

```sql
SELECT DATEPART(YEAR, CAST('2025-03-05' AS DATE)) AS Y, DATEPART(MONTH, CAST('2025-03-05' AS DATE)) AS M, DATEPART(DAY, CAST('2025-03-05' AS DATE)) AS D;
```

You must see Y 2025, M 3 and D 5.

1. Write a query on `#Orders`. Show `DATEPART(YEAR, OrderDate)` as `OrderYear` and `DATEPART(MONTH, OrderDate)` as `OrderMonth`.
2. Show `COUNT(*)` as `Orders`. Write the same two `DATEPART` calls in `GROUP BY`.
3. Sort by `OrderYear`, then by `OrderMonth`.
4. Run it. You must see 24 rows. The first row is 2024, 1 and 4246.

### Step 2: Add and count days with DATEADD and DATEDIFF
New idea: `DATEADD(part, number, date)` adds a number of days, months or years to a date. `DATEDIFF(part, start, end)` counts how many part borders lie between two dates. It does not count full periods.

```sql
SELECT DATEADD(DAY, 30, OrderDate) AS DueDate, DATEDIFF(DAY, OrderDate, CAST('2025-12-31' AS DATE)) AS DaysOld
FROM #Orders WHERE OrderID = 1;
SELECT DATEDIFF(YEAR, CAST('2024-12-31' AS DATE), CAST('2025-01-01' AS DATE)) AS Years;
```

You must see DueDate 2024-02-01 and DaysOld 729. Then you must see Years 1. One day apart can be one year apart, because the date crosses a year border.
For a range, keep the start date and do not keep the end date: `date >= start AND date < end`. This works for every kind of date value.

1. Write a query on `#Orders` that shows `COUNT(*)` as `LastThirtyDays`.
2. Keep the rows with `OrderDate >= DATEADD(DAY, -30, CAST('2025-07-01' AS DATE))`.
3. Also keep only the rows with `OrderDate < CAST('2025-07-01' AS DATE)`.
4. Run it. You must see 4110.

### Step 3: The first day of the month
New idea: `DATEFROMPARTS(year, month, day)` builds a date from three numbers. Use it with `DATEPART` to turn every date into the first day of its month. Then you can group by month. `EOMONTH(date)` gives the last day of the month.

```sql
SELECT DATEFROMPARTS(2025, 6, 1) AS FirstDay, EOMONTH(CAST('2025-06-15' AS DATE)) AS LastDay;
```

You must see FirstDay 2025-06-01 and LastDay 2025-06-30.

1. Write a query on `#Orders`. Show `DATEFROMPARTS(DATEPART(YEAR, OrderDate), DATEPART(MONTH, OrderDate), 1)` as `MonthStart`.
2. Show `COUNT(*)` as `Orders`. Write the same `DATEFROMPARTS` call in `GROUP BY`.
3. Sort by `MonthStart`.
4. Run it. You must see 24 rows. The first row is 2024-01-01 with 4246.

### Step 4: Count and cut text from the left with LEN and LEFT
New idea: `LEN(text)` counts the characters. `LEFT(text, n)` takes the first n characters.

```sql
SELECT LEN('ann@x.com') AS N, LEFT('ann@x.com', 3) AS L;
```

You must see N 9 and L ann.

1. Write a query on `#Contacts`. Show `CustomerID`.
2. Show `LEFT(LastName, 3)` as `Short` and `LEN(Email)` as `EmailLength`.
3. Keep only the rows where `LEN(Email) > 22`.
4. Run it. You must see 384 rows. The longest `EmailLength` is 25.

### Step 5: Cut text in the middle with CHARINDEX and SUBSTRING
New idea: `CHARINDEX(find, text)` gives the place of the first match, or 0 if there is none. `SUBSTRING(text, start, length)` takes characters from the place `start`. Use them together to cut text at a mark.

```sql
SELECT CHARINDEX('@', 'ann@x.com') AS At, SUBSTRING('ann@x.com', 5, 1) AS S;
```

You must see At 4 and S x. `RIGHT(text, n)` takes the last n characters. `UPPER` and `LOWER` change the case.

1. Write a query on `#Contacts`. Show `CustomerID` and `Email`.
2. Show `LEFT(Email, CHARINDEX('@', Email) - 1)` as `UserName`.
3. Show `SUBSTRING(Email, CHARINDEX('@', Email) + 1, 100)` as `Domain`.
4. Run it. You must see 2000 rows. For CustomerID 1, UserName is raj.khan1 and Domain is work.org.

If `CHARINDEX` finds no `@`, it gives 0. Then `LEFT(Email, -1)` gives error 537: `Invalid length parameter passed to the LEFT or SUBSTRING function.`

### Step 6: Join text with CONCAT
New idea: `CONCAT(a, b, c)` joins values into one text. It treats NULL as an empty text.

```sql
SELECT CONCAT('Ann', ' ', 'Lee') AS FullName, CONCAT('Ann', NULL, 'Lee') AS WithNull;
```

You must see FullName Ann Lee and WithNull AnnLee.

1. Write a query on `#Contacts`. Show `CustomerID`.
2. Show `CONCAT(FirstName, ' ', LastName)` as `FullName`.
3. Keep only the rows where `CustomerID IN (1, 2, 3)`.
4. Run it. You must see 3 rows: Raj Khan, Eve Lopez and Tom Smith.

SQL Server can also join text with `+`, for example `FirstName + ' ' + LastName`. With `+`, one NULL makes the whole result NULL. `CONCAT` does not do this.

In this course, use `CONCAT`. The checker runs on DuckDB, and DuckDB does not accept `+` on text. The checker changes a simple `+` on text to its own join, so your file can still pass.

It can miss a `+` on text when it cannot see that the values are text. In that case the checker gives a DuckDB error. SQL Server itself accepts the `+`.

### Step 7: Search text with LIKE
New idea: `LIKE` tests a pattern. The sign `%` matches any number of characters. The sign `_` matches exactly one character.

```sql
SELECT Name FROM (VALUES ('Raj'), ('Rob'), ('Ann'), ('Ray')) AS t(Name) WHERE Name LIKE 'R%';
SELECT Name FROM (VALUES ('Raj'), ('Rob'), ('Ann'), ('Ray')) AS t(Name) WHERE Name LIKE 'R_j';
```

You must see Raj, Rob and Ray. Then you must see Raj.

1. Write a query on `#Contacts`. Show `CustomerID` and `Email`.
2. Keep the rows where `Email LIKE '%@work.org'`.
3. Also keep only the rows where `LastName LIKE 'K%'`.
4. Run it. You must see 191 rows. Without the last name rule you see 572 rows.

### Step 8: Change data types with CAST and TRY_CONVERT
New idea: `CAST(value AS type)` changes the data type. `TRY_CONVERT(type, value)` does the same, but it gives NULL when the value does not fit, and not an error.

```sql
SELECT CAST('12' AS INT) + 1 AS Plus1, TRY_CONVERT(INT, 'n/a') AS Bad;
```

You must see Plus1 13 and Bad NULL.

1. Write a query on `#Contacts`. Show `CustomerID` and `SignupText`.
2. Show `TRY_CONVERT(DATE, SignupText)` as `SignupDate`.
3. Keep only the rows where `TRY_CONVERT(DATE, SignupText) IS NULL`.
4. Run it. You must see 20 rows. Every `SignupText` says unknown.

`CAST('abc' AS INT)` gives error 245: `Conversion failed when converting the varchar value 'abc' to data type int.` `CAST('2025-02-30' AS DATE)` gives error 241: `Conversion failed when converting date and/or time from character string.` Use `TRY_CONVERT` to find the bad rows first.
`COUNT(TRY_CONVERT(DATE, SignupText))` skips NULL, so it counts only the good dates. You must see 1980 for the good dates.

### Step 9 (optional): Write a date as text with CONVERT
New idea: `CONVERT(type, value, style)` does the same work as `CAST`, and it can take a style number. Style 23 writes a date as year-month-day. Style 103 writes day/month/year.

```sql
SELECT CONVERT(VARCHAR(10), OrderDate, 23) AS IsoDate, CONVERT(VARCHAR(10), OrderDate, 103) AS UkDate
FROM #Orders WHERE OrderID = 1;
```

You must see IsoDate 2024-01-02 and UkDate 02/01/2024.

1. Write a query on `#Orders` for `OrderID IN (1, 2, 3)`. Show `OrderID`.
2. Show `CONVERT(VARCHAR(10), OrderDate, 23)` as `IsoDate`.
3. Run it. You must see 3 rows: 2024-01-02, 2024-01-03 and 2024-01-04.

You can skip this step. The checker tests it only when you write it.

### Step 10: Your problem, from a blank space
This step has no instructions for the code. It is normal to feel stuck. Use the card.

**The request:** The manager wants the returned orders for each month of 2025. Show the first day of the month and the number of orders.

Save the result in `#Answer` with the columns `MonthStart`, `Orders`. Start with `DROP TABLE IF EXISTS #Answer;`.
You must see 12 rows in `SELECT COUNT(*) FROM #Answer;`.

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

1. Why does `DATEDIFF(YEAR, '2024-12-31', '2025-01-01')` give 1?
2. When do you use `TRY_CONVERT` and not `CAST`?

## Check
Type `python go.py check` in the black window. The checker runs your file on a test copy of the data.
This checker is for practice only. It uses DuckDB, not SQL Server. It can accept code that SQL Server rejects.

The lesson passes only when `selftest.sql` shows `LESSON PASSED` on SQL Server.

1. Open a NEW query window in SSMS. Open `selftest.sql` in it.
2. In `work.sql`, copy everything under the line `-- YOUR CODE STARTS HERE`.
3. Paste it between the lines `-- PASTE START` and `-- PASTE END`.
4. Press F5. Look at the LAST two grids.

`FAIL` or `NOT RUN` tells you what to fix. A red error message is also useful. Read its first line.
