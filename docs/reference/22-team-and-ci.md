# Work in a team
lessons: 065, 066
Another person reads the logic before it is live.

### Habits
Use: Small, safe changes.
```text
Pull request     push a branch, open a PR, another person reads it
Small commits    one change each, so you can find and undo a mistake
CI               run the tests on each PR
Data contract    column names, types, grain and owner, written down
Freshness check  compare max(load_time) with now; find a stopped feed early
Safe to rerun    delete and insert one period in one transaction
SQL style        sqlfluff lint models
```

### CI file
Use: Save as .github/workflows/ci.yml.
```yaml
name: ci
on: pull_request
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-python@v6
        with: {python-version: "3.13"}
      - run: pip install -r requirements.txt
      - run: pytest
```
