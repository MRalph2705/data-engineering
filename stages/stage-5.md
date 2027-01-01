# Stage 5: AI engineer (outline)

Goal: build a small feature that uses a language model, and show with numbers how often it is right.
Tools in this area change fast. Write this stage only when you reach it. See `docs/what-changed.md`.

## Planned topics
1. Call a model from Python. Structured output. Errors, retries and cost.
2. Evaluation: a set of questions with known answers, before any change.
3. Retrieval and embeddings.
4. Tools and agents, with read-only access first.
5. Prompt injection, private data and information governance.
6. A small service: logs, monitoring and a stop switch.

## Entry test
1. Call a web API from an empty file, handle a failure and test it without the network.
2. Write a check that compares 20 answers with 20 known answers and prints the share that is right.
3. Load the answers into a table with a transaction.

## Exit task
A question helper over invented data with an evaluation set, a cost for each question and a list of failures.
This course does not promise a job title, a job or remote work.
