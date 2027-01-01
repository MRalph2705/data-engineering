# Stage 2: Reliable loads (outline)

Goal: a load that can run twice, can fail halfway and can receive late data, and still gives the right table.

## Planned lessons
1. Grain and star schema (old lessons 027, 029, 032).
2. Slowly changing dimension type 2, with a guard against an old batch (old lesson 028 needs this fix).
3. Transactions: `BEGIN TRAN`, `XACT_ABORT`, `TRY...CATCH`, `THROW` (new).
4. Idempotent loads, late rows and watermarks, inside a transaction (old lesson 041).
5. Reconciliation, data quality rules and a rejected-rows table (new).
6. Logging and restart after a failure (new).
7. Python to SQL Server loads with parameters and bulk insert (builds on lesson 064).
8. [HOME] Stored procedures and SQL Agent (new).

## Entry test (no AI, empty files, two blocks of 33:33)
1. SQL: from a staging temp table with duplicate keys, keep the newest row for each key.
2. SQL: update the rows that exist and insert the others. Run it twice. The counts stay the same.
3. Python: read a csv file, split good and bad rows, and test it with pytest.

## Exit task
A load script with a transaction. The assessor stops it halfway and then sends an old batch again. The target stays right.
