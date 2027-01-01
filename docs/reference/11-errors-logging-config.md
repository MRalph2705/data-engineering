# Errors, logging and settings
lessons: 015, 016
A pipeline runs when nobody watches it. It must log what it did, fail clearly and read settings from outside the code.

```python setup
import argparse, logging, os, sys, time
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s", stream=sys.stdout)
log = logging.getLogger("sales_etl")
```

### try, except, finally, raise
Use: Catch only the errors you expect. Do not use a bare except.
```python
try:
    open("no_such_file.csv", encoding="utf-8")
except FileNotFoundError as error:
    log.warning("No file: %s", error.filename)
finally:
    print("finally always runs")

try:
    columns = ["a", "b"]
    if len(columns) != 7:
        raise ValueError(f"Expected 7 columns, got {len(columns)}")
except (ValueError, KeyError) as error:
    print(error)
```

### Your own exception
Use: Separate bad data from broken code.
```python
class DataQualityError(Exception):
    pass

try:
    raise DataQualityError("negative quantity in order 1002")
except DataQualityError as error:
    log.error("%s", error)
```

### Log to a file
Use: Keep a history of each run.
```python
handler = logging.FileHandler("etl.log", encoding="utf-8")
log.addHandler(handler)
log.info("Loaded %d rows", 5)
handler.close()
print(open("etl.log", encoding="utf-8").read().strip())
```

### Settings from the environment and .env
Use: Keep secrets and settings out of the code. Needs python-dotenv.
```python
from pathlib import Path
from dotenv import load_dotenv

Path(".env").write_text("BATCH_SIZE=500\n", encoding="utf-8")
os.environ.pop("BATCH_SIZE", None)
print(os.getenv("BATCH_SIZE", "10000"))
load_dotenv(".env")
print(os.getenv("BATCH_SIZE", "10000"))
```

### Command-line options
Use: Run python load.py --date 2026-03-02. With no --date, use today.
```python
from datetime import date

parser = argparse.ArgumentParser()
parser.add_argument("--date", type=date.fromisoformat, default=date.today())
args = parser.parse_args(["--date", "2026-03-02"])      # in a real script: parse_args()
print(args.date)
```

### Retry a network call
Use: Try 3 times, wait longer each time, then fail. requests has its own ConnectionError.
```python
import requests

def get_with_retry(url, attempts=3):
    for attempt in range(attempts):
        try:
            return requests.get(url, timeout=5)
        except requests.exceptions.ConnectionError:
            log.warning("attempt %d failed", attempt + 1)
            if attempt == attempts - 1:
                raise
            time.sleep(2 ** attempt)

try:
    get_with_retry("http://127.0.0.1:1/")
except requests.exceptions.ConnectionError:
    print("gave up")
```
Trap: "except ConnectionError" (the built-in) does not catch the error from requests.

### Example: pipeline entry point
Use: Exit code 0 means success. Another code tells the scheduler it failed.
```python
def run_load(day):
    return 5

def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True)
    args = parser.parse_args(argv)
    try:
        rows = run_load(args.date)
        log.info("Load OK for %s: %d rows", args.date, rows)
        return 0
    except Exception:
        log.exception("Load FAILED for %s", args.date)
        return 1

print("exit code", main(["--date", "2026-03-02"]))     # in a real script: sys.exit(main(sys.argv[1:]))
```
