# 022 [WORK] Gaps and islands: runs of consecutive days
Part: SQL
Where: WORK (SQL Server 2017, temporary tables only)
Time: 2 to 3 blocks of 33:33 (an estimate, not measured)

## Goal
Find the runs of consecutive days (the islands) in a table of logins. Find the runs of missing days (the gaps) between them.

## Look first
Open `work.sql` in SSMS. Select the SETUP block at the top and press F5. It builds `#Customers`, `#Orders` and a small table `#Logins`.

`#Logins` has the columns `UserID` and `LoginDate`. It holds 3 users and 45 days, from 2025-03-01 to 2025-04-14. A user can log in more than once on one day.

Highlight the query below and press F5.

```sql
SELECT UserID, COUNT(*) AS LoginRows FROM #Logins GROUP BY UserID ORDER BY UserID;
```

You must see 42 rows for user 1, 48 rows for user 2 and 28 rows for user 3. This is 118 rows in total.

## Build
You can stop after any step. Save with Ctrl and S, and continue in the next block.

Write all your code under the line `-- YOUR CODE STARTS HERE` in `work.sql`.

### Step 1: One row for each user and day
New idea: the island trick needs one row for each day. Some users have two rows on the same day. `SELECT DISTINCT` removes the duplicate rows.

1. Write a query that returns the distinct pairs of `UserID` and `LoginDate` from `#Logins`.
2. Save the result in `#LoginDays`.
3. Run `SELECT COUNT(*) FROM #LoginDays;`. You must see 95.

### Step 2: The islands
New idea: number the days of each user with `ROW_NUMBER`. Then subtract the row number, in days, from the date. All days of one island give the same result.
Study this example. The days 1, 2 and the days 4, 5, 6 are two islands.

```sql
SELECT LoginDate,
       ROW_NUMBER() OVER (ORDER BY LoginDate) AS RowNo,
       DATEADD(DAY, -ROW_NUMBER() OVER (ORDER BY LoginDate), LoginDate) AS GroupKey
FROM (VALUES (CAST('2025-03-01' AS DATE)), (CAST('2025-03-02' AS DATE)), (CAST('2025-03-04' AS DATE)),
             (CAST('2025-03-05' AS DATE)), (CAST('2025-03-06' AS DATE))) AS t(LoginDate);
```

You must see GroupKey 2025-02-28 for the first two rows. You must see GroupKey 2025-03-01 for the last three rows.

When a day has no login, the date jumps by 2 or more but the row number goes up by 1. So the key changes.

1. In a first CTE, query `#LoginDays`. Add `RowNo`. Use `PARTITION BY UserID ORDER BY LoginDate`.
2. In a second CTE, add `GroupKey`. Use `DATEADD(DAY, -RowNo, LoginDate)`.
3. Group by `UserID` and `GroupKey`.
4. Show `UserID`, `MIN(LoginDate)` as `StartDate`, `MAX(LoginDate)` as `EndDate` and `COUNT(*)` as `Days`.
5. Save the result in `#Islands`.
6. Run `SELECT COUNT(*) FROM #Islands;`. You must see 28 islands. User 1 has 10, user 2 has 7 and user 3 has 11.
7. Look at user 1. The first island must be 2025-03-01 to 2025-03-04 with 4 days. The longest island of user 1 is 2025-03-26 to 2025-04-02 with 8 days.

### Step 3: The gaps
New idea: a gap is a run of days between two logins with no login. Use `LEAD` to see the next login day. If the next login is more than 1 day later, there is a gap.
`GapStart` is the day after the login. `GapEnd` is the day before the next login.

1. Query `#LoginDays`. Add `NextLogin`. Use `LEAD(LoginDate)` with `PARTITION BY UserID ORDER BY LoginDate`.
2. Keep the rows where `DATEDIFF(DAY, LoginDate, NextLogin)` is more than 1.
3. Show `UserID`, `GapStart`, `GapEnd` and `MissingDays`. `MissingDays` is `DATEDIFF(DAY, LoginDate, NextLogin) - 1`.
4. Save the result in `#Gaps`.
5. Run `SELECT COUNT(*) FROM #Gaps;`. You must see 25 gaps.
6. Look for the longest gap. You must see user 3, from 2025-03-12 to 2025-03-16, with 5 missing days.

A gap after the last login of a user does not appear. There is no next login, so `LEAD` gives NULL, and NULL is never more than 1.

### Step 4: See the mistake
New idea: none. Run the island trick on `#Logins` and not on `#LoginDays`. The query runs without an error, but the answer is wrong.
A duplicate row adds 1 to the row number and 0 to the date.

1. Number the rows of `#Logins` with `ROW_NUMBER`. Use `PARTITION BY UserID ORDER BY LoginDate`.
2. Compute the `GroupKey` as in Step 2.
3. Count the distinct pairs of `UserID` and `GroupKey`.
4. Save the one number in `#BrokenIslands`. Name the column `BrokenCount`.
5. Run `SELECT * FROM #BrokenIslands;`. You must see 21. The right answer is 28.

### Step 5: Your problem, from a blank space
This step has no instructions for the code. It is normal to feel stuck. Use the card.

**The request:** The product team wants the longest run of login days for each user. If two runs have the same length, take the earlier one.

Save the result in `#Answer` with the columns `UserID`, `StartDate`, `Days`. Start with `DROP TABLE IF EXISTS #Answer;`.
You must see 3 rows in `SELECT COUNT(*) FROM #Answer;`.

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
At the bottom of `work.sql`, write 2 to 4 sentences after `-- EXPLAIN:` in your own words. Answer these three questions. Write at least 40 words.

1. Why is the date minus the row number the same for all days of one island?
2. Why does the value change when a day has no login?
3. Why must you remove duplicate days before you use the trick?

## Check
Before each `SELECT ... INTO #Name`, write `DROP TABLE IF EXISTS #Name;` so you can run the file again. Use this form in every SQL lesson.
Do not write the older `IF OBJECT_ID('tempdb..#Name') IS NOT NULL` form. The checker is built for `DROP TABLE IF EXISTS`.

Type `python go.py check` in the black window. The checker runs your file on a test copy of the data.
This checker is for practice only. It uses DuckDB, not SQL Server. It can accept code that SQL Server rejects.

The lesson passes only when `selftest.sql` shows `LESSON PASSED` on SQL Server.

1. Open a NEW query window in SSMS. Open `selftest.sql` in it.
2. In `work.sql`, copy everything under the line `-- YOUR CODE STARTS HERE`.
3. Paste it between the lines `-- PASTE START` and `-- PASTE END`.
4. Press F5. Look at the LAST two grids.

`FAIL` or `NOT RUN` tells you what to fix. A red error message is also useful. Read its first line.
