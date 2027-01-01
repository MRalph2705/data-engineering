# Stage 4: Cloud with Azure and Microsoft Fabric, then Spark (outline)

Goal: run the pipeline of stage 3 in one cloud, know what it costs, and use Spark when the data needs it.
One cloud track only. Do the cloud work at home, with invented data and a spending limit.

## Planned lessons
1. Storage, files and Parquet. Lakehouse and warehouse.
2. Ingest with pipelines. Transform with SQL.
3. Tests and models with dbt.
4. Identity, permissions, cost and auto-stop.
5. Spark first job, joins, failure modes and tuning (old lessons 044 to 047).

Microsoft publishes the skills list for exam DP-700 (Fabric Data Engineer). The list is dated 19 October 2026.
It was read on 1 January 2027: https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/dp-700
The exam is a guide to topics. It is not a condition of this course. Check the page again before you plan or pay.

## Entry test
1. Show a pipeline of your own that runs on a schedule and that has tests in CI.
2. Change it live so that a new column arrives from the source.
3. Say which step fails first with 100 times more data, and why.

## Exit task
The same data in the cloud, with a run log, a cost note and a way to delete all of it.
