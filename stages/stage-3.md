# Stage 3: Design, speed and shipping (outline)

Goal: explain a design, make a slow query fast with evidence, and release a change safely.

## Planned lessons
1. Reads, scans, indexes and sargable queries (old lessons 024 to 026).
2. [HOME] Actual plans, statistics, Query Store, columnstore (old lessons 058 to 062).
3. [HOME] A dimensional model on AdventureWorksDW (old lesson 063).
4. Batch or stream, and a small log (old lessons 042, 043, 049).
5. Design walkthrough with numbers, consistency (old lessons 048, 050, 051).
6. Branches, pull requests, code review and CI (builds on lessons 065 and 066).
7. Orchestration: schedule, dependencies, retries, alerts (new).
8. Security: least privilege, secrets, masking, small numbers (new).

## Entry test
1. Take an unseen broken load and make it safe to run twice.
2. Write three tests that fail on the broken version.
3. Explain the grain of each table in the result.

## Exit task
A scheduled pipeline in your own repository with tests, a pull request and a one-page design. The assessor asks for one change.
