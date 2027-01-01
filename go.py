"""The one command for the whole course.

    python go.py                 show the next lesson to do
    python go.py check           check your work for the next lesson
    python go.py check 001       check lesson 001
    python go.py ssms 001        record the SQL Server result: paste the LAST grid of selftest.sql
    python go.py ssms 001 out.txt    the same, from a text file
    python go.py testout         start the SQL test-out (skip lessons 001 to 008 that you already know)
    python go.py testout check   check the test-out in the practice checker
    python go.py testout ssms    record the SQL Server result of the test-out
    python go.py list            show every lesson and where you are
    python go.py answer 001 2    teacher copy only, and only after a real attempt
    python go.py ci              check every lesson that you changed (used by GitHub)

Windows: use  py go.py

A SQL lesson has two gates. The practice checker (DuckDB) gives fast feedback. The lesson is PASSED only
when selftest.sql says LESSON PASSED on SQL Server.

progress.json: {"version": 2, "lessons": {"001": {"status": "practice", "date": "2027-01-01"}}}
status is "practice" (practice checker only), "passed" or "tested-out".
"""
import datetime
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import attempt  # noqa: E402

PROGRESS = ROOT / "progress.json"
ATTEMPTS = ROOT / "attempts.json"
NEEDED = ("pytest", "duckdb", "sqlglot", "pandas")


def read_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default
    except ValueError:
        print(f"{path.name} is damaged, so it is ignored. Delete it or restore it from Git.")
        return default


def load_attempts():
    return read_json(ATTEMPTS, {})


def course_ids():
    """Lesson ids in teaching order, from course.json."""
    course = json.loads((ROOT / "course.json").read_text(encoding="utf-8"))
    return [i for stage in course.values() for i in stage]


def lessons():
    folders = {f.name.split("-")[0]: f for f in (ROOT / "lessons").iterdir() if (f / "README.md").exists()}
    out = []
    for lesson_id in course_ids():
        folder = folders.get(lesson_id)
        if not folder:
            continue
        text = (folder / "README.md").read_text(encoding="utf-8-sig")
        where = re.search(r"^Where:\s*(\w+)", text, re.MULTILINE)
        part = re.search(r"^Part:\s*(.+)$", text, re.MULTILINE)
        work = attempt.work_file(folder)
        out.append({"id": lesson_id, "folder": folder, "title": text.splitlines()[0].lstrip("# ").strip(),
                    "where": where.group(1) if where else "WORK", "part": part.group(1).strip() if part else "",
                    "sql": bool(work and work.suffix == ".sql" and (folder / "selftest.sql").exists())})
    return out


def load():
    data = read_json(PROGRESS, {})
    if data.get("version") == 2:
        return data["lessons"]
    return {k: {"status": "passed", "date": ""} for k, v in data.items() if v is True}


def record(done, lesson_id, status):
    if done.get(lesson_id, {}).get("status") in ("passed", "tested-out") and status == "practice":
        return
    done[lesson_id] = {"status": status, "date": datetime.date.today().isoformat()}
    PROGRESS.write_text(json.dumps({"version": 2, "lessons": done}, indent=1), encoding="utf-8")


def next_lesson(items, done):
    return next((l for l in items if l["id"] not in done), None)


def waiting_for_sql_server(items, done):
    return [l["id"] for l in items if done.get(l["id"], {}).get("status") == "practice"]


def show(lesson):
    rel = lesson["folder"].relative_to(ROOT).as_posix()
    print(f"\nNEXT: {lesson['title']}")
    print(f"  Part: {lesson['part']}   Where: {lesson['where']}")
    print(f"  1. Open  {rel}/README.md  and follow it.")
    work = attempt.work_file(lesson["folder"])
    if work:
        print(f"  2. Write your answer in  {rel}/{work.name}")
    print(f"  3. Save, then type  python go.py check {lesson['id']}")


def setup_problem():
    missing = [name for name in NEEDED if importlib.util.find_spec(name) is None]
    if missing:
        print(f"YOUR SETUP IS NOT READY. This is not a mistake in your work.\nMissing: {', '.join(missing)}")
        print("Type:  python -m pip install -r requirements.txt     (Windows: py -m pip ...)")
    return bool(missing)


def _timeout_args():
    return ["--timeout=120"] if importlib.util.find_spec("pytest_timeout") else []


def run_check(lesson):
    """Return (passed, text to print)."""
    run = subprocess.run([sys.executable, "-m", "pytest", str(lesson["folder"] / "check.py"), "-q", "-x",
                          "--tb=short", "--no-header", "-p", "no:cacheprovider"] + _timeout_args(), cwd=ROOT, capture_output=True, text=True)
    text = re.sub(r"\x1b\[[0-9;]*m", "", run.stdout + run.stderr)
    if run.returncode == 0:
        return True, ""
    if "NOT WRITTEN YET" in text:
        hit = re.search(r"^E\s.*?(NOT WRITTEN YET[^\n]*)", text, re.MULTILINE) or re.search(r"(NOT WRITTEN YET[^\n]*)", text)
        return False, hit.group(1)
    missing = re.search(r"ModuleNotFoundError: No module named '([\w.]+)'", text)
    if missing and not (lesson["folder"] / (missing.group(1) + ".py")).exists():
        return False, (f"Python cannot find the module '{missing.group(1)}'. If the name is spelled right, "
                       "install it: python -m pip install -r requirements.txt")
    lines = [l for l in text.splitlines() if l.startswith(("E ", "FAILED")) or l.lstrip().startswith(">")]
    shown = "\n".join("  " + l[:200] for l in (lines or text.splitlines())[:12])
    return False, f"NOT YET: {lesson['title']}\n{shown}\n  Read the FIRST message only. Fix that one thing, then check again."


def check(lesson, done):
    real = attempt.is_attempt(lesson["folder"])
    ok, message = run_check(lesson)
    if real:
        tries = load_attempts()
        tries[lesson["id"]] = True
        ATTEMPTS.write_text(json.dumps(tries), encoding="utf-8")
    if not ok:
        print("\n" + message)
        return False
    if lesson["sql"]:
        record(done, lesson["id"], "practice")
        if done[lesson["id"]]["status"] == "practice":
            print(f"\nPRACTICE PASS: {lesson['title']}")
            print("This checker is DuckDB, not SQL Server. The lesson is NOT passed yet.")
            rel = lesson["folder"].relative_to(ROOT).as_posix()
            print(f"  1. Open {rel}/selftest.sql in SSMS and follow its first lines.")
            print(f"  2. Type  python go.py ssms {lesson['id']}  and paste the last grid.")
            return True
    else:
        record(done, lesson["id"], "passed")
    print(f"\nPASSED: {lesson['title']}")
    return True


def read_paste(path):
    if path:
        return Path(path).read_text(encoding="utf-8-sig", errors="replace")
    print("Paste the SQL Server result here. Then type END on a new line and press Enter.")
    lines = []
    for line in sys.stdin:
        if line.strip() == "END":
            break
        lines.append(line)
    return "".join(lines)


def ssms(lesson, done, path):
    if not lesson["sql"]:
        print("This lesson needs no ssms step. Use: python go.py check " + lesson["id"])
        return 1
    if done.get(lesson["id"], {}).get("status") is None:
        print(f"First get a practice pass: python go.py check {lesson['id']}")
        return 1
    text = read_paste(path).upper()
    if "NOT PASSED" in text or "LESSON PASSED" not in text or re.search(r"\b(FAIL|NOT RUN)\b", text):
        print("Not recorded. The text must say LESSON PASSED, with no FAIL and no NOT RUN line.")
        return 1
    record(done, lesson["id"], "passed")
    print(f"PASSED: {lesson['title']}  (you reported the SQL Server result)")
    return 0


def testout(args, done):
    import testout_kit
    return testout_kit.command(args, done, record, read_paste)


def ci(items):
    """Check every lesson whose work file is not blank."""
    changed = [l for l in items if attempt.is_attempt(l["folder"])]
    if not changed:
        print("No lesson work yet. Nothing to check.")
    bad = 0
    for lesson in changed:
        ok, message = run_check(lesson)
        print(("PRACTICE " if lesson["sql"] else "") + ("PASS " if ok else "FAIL ") + lesson["title"])
        if not ok:
            print(message)
        bad += not ok
    return 1 if bad else 0


def answer_file(lesson):
    """Only the teacher copy has a teacher folder."""
    found = sorted((ROOT / "teacher" / lesson["folder"].name).glob("answer.*"))
    return found[0] if found else None


STEP_MARK = re.compile(
    r"^(?:--|#)[ -]*(Steps? \d+(?:\s*(?:,|and|&|to)\s*(?:Steps? )?\d+)*)", re.MULTILINE)


def marker_numbers(marker_text):
    """'Step 3 and Step 4' -> [3, 4].  'Steps 3 to 5' -> [3, 4, 5]."""
    nums = [int(x) for x in re.findall(r"\d+", marker_text)]
    if re.search(r"\d\s*to\s*(?:Steps? )?\d", marker_text) and len(nums) == 2:
        return list(range(nums[0], nums[1] + 1))
    return nums


def split_steps(text):
    """Cut the answer at marker lines such as '-- Step 2' or '# Step 3 and Step 4'.
    Drop the SETUP block. Return a list of (step numbers, chunk) in file order.
    A chunk belongs to every step number named in its marker line, so 'answer 028 5'
    shows the chunk that covers step 5, even when one chunk covers several steps."""
    marker = re.search(r"^(?:--|#) YOUR CODE STARTS HERE.*$", text, re.MULTILINE)
    if marker:
        text = text[marker.end():]
    marks = list(STEP_MARK.finditer(text))
    if not marks:
        return [([], text.strip("\n"))] if text.strip() else []
    chunks = []
    for i, m in enumerate(marks):
        stop = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        body = text[m.start():stop].strip("\n")
        if i == 0 and text[:m.start()].strip():
            body = text[:m.start()].strip("\n") + "\n\n" + body
        chunks.append((marker_numbers(m.group(1)), body))
    return chunks


def show_answer(lesson, step, attempts):
    if lesson["part"].lower().startswith("behavioural"):
        print("This lesson has no answer to copy. The story must be your own, and it must be true.")
        print("Ask your teacher or a peer to read it.")
        return 0
    path = answer_file(lesson)
    if not path:
        print("This copy has no answers. Use the tutor, the README examples, or ask your teacher.")
        return 1
    if not attempts.get(lesson["id"]) or not attempt.is_attempt(lesson["folder"]):
        print("Try the lesson first. Write your own code, save, and run  python go.py check " + lesson["id"] + ".")
        print("A blank or unchanged file does not count.")
        return 1
    steps = split_steps(path.read_text(encoding="utf-8"))
    shown = [chunk for nums, chunk in steps if step is None or step in nums]
    if not shown:
        have = sorted({n for nums, _ in steps for n in nums})
        print(f"This answer has no chunk for step {step}. Steps with an answer: {have}")
        return 1
    print(f"\nANSWER: {lesson['title']}  ({path.name})")
    print("Compare it with YOUR file. Your code can differ and still be right. The check decides.\n")
    for chunk in shown:
        print(chunk + "\n")
    if step is None and len(steps) > 1:
        print("Tip: python go.py answer " + lesson["id"] + " 1  shows the answer to step 1.")
    return 0


def main(argv):
    items = lessons()
    done = load()
    by_id = {l["id"]: l for l in items}
    command = argv[0] if argv else ""
    if command in ("check", "ci", "testout") and setup_problem():
        return 2
    wanted = argv[1] if len(argv) > 1 else None
    if command == "testout":
        return testout(argv[1:], done)
    if command == "ci":
        return ci(items)
    if command == "list":
        marks = {"passed": "x", "tested-out": "x", "practice": "~"}
        for l in items:
            print(f"  [{marks.get(done.get(l['id'], {}).get('status'), ' ')}] {l['title']}")
        print("  x = passed   ~ = practice checker only, SQL Server still to do")
        return 0
    if command in ("check", "answer", "ssms"):
        lesson = by_id.get(wanted) if wanted else next_lesson(items, done)
        if not lesson:
            print("No such lesson, or all lessons are done.")
            return 1
        if command == "check":
            return 0 if check(lesson, done) else 1
        if command == "ssms":
            return ssms(lesson, done, argv[2] if len(argv) > 2 else None)
        step = int(argv[2]) if len(argv) > 2 and argv[2].isdigit() else None
        return show_answer(lesson, step, load_attempts())
    if command:
        print(__doc__)
        return 1
    finished = [i for i in done if done[i]["status"] != "practice"]
    nxt = next_lesson(items, done)
    print(f"{len(finished)} of {len(items)} lessons passed.")
    waiting = waiting_for_sql_server(items, done)
    if waiting:
        print(f"Waiting for SQL Server: {', '.join(waiting)}.  Use: python go.py ssms <number>")
    if nxt:
        show(nxt)
    else:
        print("You have done every lesson of this stage.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
