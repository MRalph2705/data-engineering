# Projects, Git and scheduling
lessons: 065, 016
Write code that another person can run, read and change.

### Folder layout
Use: One layout for each pipeline.
```text
sales-etl/
  etl/__init__.py  extract.py  clean.py  load.py  main.py
  tests/test_clean.py
  .env.example      (setting names only, no secrets)
  .gitignore        (includes .env and .venv)
  requirements.txt
  README.md
```

### Virtual environment
Use: Packages per project.
```bash norun: installs from the internet; activate line differs by system
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS or Linux
pip install -r requirements.txt
pip freeze > requirements.txt
```

### Git: commit and branch
Use: Keep a history of each change. Work on a branch.
```bash
git init -q -b main demo && cd demo
git config user.email "student@example.com"
git config user.name "Student"
echo "print('hello')" > load.py
git add load.py && git commit -q -m "Add load script"
git switch -q -c feature/dedupe
echo "# dedupe" >> load.py
git commit -q -am "Add dedupe step"
git log --format=%s
git branch --show-current
```
Check `git status` before `git add .` so that you never commit secrets or data.

### ruff: lint and format
Use: Find errors and keep one style.
```bash
printf 'import os\nx=1\n' > bad.py
ruff check --no-cache --output-format concise bad.py || true
ruff format --no-cache bad.py
cat bad.py
```

### Run as a module
Use: Run from the project root.
```bash
mkdir -p etl && echo "" > etl/__init__.py
echo "print('running')" > etl/main.py
python -m etl.main --date 2026-03-02
```

### Schedule a daily run
Use: Windows Task Scheduler or cron. Give --date a default of today in the code.
```text
Windows action:  C:\sales-etl\.venv\Scripts\python.exe -m etl.main      (Start in: C:\sales-etl)
cron, 02:00:     0 2 * * * cd /opt/sales-etl && .venv/bin/python -m etl.main
```
For many dependent jobs use an orchestrator: Airflow, Dagster, Prefect or Azure Data Factory.

### Docker
Use: The same environment on each machine.
```bash norun: needs a Dockerfile and a Docker service
docker build -t sales-etl .
docker run --rm sales-etl
```
