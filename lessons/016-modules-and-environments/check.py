"""Check for lesson 016. Run it with: python go.py check"""
import datetime
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import pybasics_kit as kit  # noqa: E402

FOLDER = Path(__file__).parent
WORK = FOLDER / "work.py"
LINE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)\s*(==|>=|<=|~=|!=|>|<)\s*(\d+(\.\d+)*)$")


@pytest.fixture(scope="module")
def w():
    return kit.load_work(WORK)


def test_standard_library_tour(w):
    kit.same(w.hypotenuse, (3, 4), 5.0)
    kit.same(w.hypotenuse, (5, 12), 13.0)
    kit.same(w.days_between, ("2024-01-01", "2024-02-01"), 31)
    kit.same(w.days_between, ("2024-02-28", "2024-03-01"), 2, hint="2024 is a leap year.")
    kit.same(w.days_between, ("2024-05-05", "2024-05-05"), 0)
    got = kit.call(w.days_between, "2023-12-31", "2024-12-31")
    assert isinstance(got, int), f"days_between must give a whole number (int). It gives {got!r}. Use .days."
    kit.same(w.most_common_word, ("the cat and the hat",), "the")
    kit.same(w.most_common_word, ("Go go GO stop",), "go", hint="Use lower case before you count.")


def test_seeded_rolls_and_file_stem(w):
    a = kit.call(w.seeded_rolls, 20, 1)
    assert len(a) == 20, f"seeded_rolls(20, 1) must give 20 rolls. It gives {len(a)}."
    assert all(isinstance(x, int) and 1 <= x <= 6 for x in a), f"Each roll must be a whole number from 1 to 6. You have {a!r}."
    assert a == w.seeded_rolls(20, 1), "The same seed must give the same list. Use random.Random(seed)."
    assert a != w.seeded_rolls(20, 2), "A different seed must give a different list."
    kit.same(w.seeded_rolls, (0, 5), [])
    kit.same(w.file_stem, ("data/sales_2024.csv",), "sales_2024")
    kit.same(w.file_stem, ("report.txt",), "report")
    kit.same(w.file_stem, ("a/b/c.tar.gz",), "c.tar")


def run_python(*args):
    return subprocess.run([sys.executable, *args], cwd=FOLDER, capture_output=True, text=True, timeout=60)


def test_import_prints_nothing_and_script_prints_one_line(w):
    imported = run_python("-c", "import work")
    assert imported.returncode == 0, f"import work fails: {imported.stderr.strip().splitlines()[-1:]}"
    assert imported.stdout == "", (f"import work printed {imported.stdout!r}. A module must not run code when you import it. "
                                   "Put the call of main() under: if __name__ == \"__main__\":")
    script = run_python("work.py")
    assert script.returncode == 0, f"python work.py fails: {script.stderr.strip().splitlines()[-1:]}"
    assert script.stdout.splitlines() == ["days: 31"], (
        f"python work.py must print the one line 'days: 31'. It printed {script.stdout!r}. "
        "Did you add the if __name__ == \"__main__\": block?")


def validate(text):
    """Return a dict name -> operator and version, or raise AssertionError with a plain message."""
    found, comments = {}, 0
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            comments += 1
            continue
        assert not line.lower().startswith(("pip", "python", "import")), (
            f"Line {number} is {line!r}. A requirements file lists packages. It does not hold commands.")
        match = LINE.match(line)
        assert match, f"Line {number} is {line!r}. Write a package, a rule and a version, for example pandas>=2.0 (no spaces needed)."
        found[match.group(1).lower()] = (match.group(2), match.group(3))
    return found, comments


def test_requirements_text(w):
    if w.REQUIREMENTS is None:
        raise kit.NotWritten("NOT WRITTEN YET: REQUIREMENTS is still None. Write the text of a requirements file.")
    assert isinstance(w.REQUIREMENTS, str), "REQUIREMENTS must be text."
    found, comments = validate(w.REQUIREMENTS)
    assert comments >= 1, "Add one comment line that starts with # and says what the file is for."
    for name in ("pandas", "pytest", "requests"):
        assert name in found, f"The requirements file needs a line for {name}."
    assert found["pandas"][0] == ">=" and found["pandas"][1] == "2.0", f"pandas must be at least 2.0: pandas>=2.0. You have pandas{''.join(found['pandas'])}."
    assert found["pytest"][0] == ">=" and found["pytest"][1] == "8.0", f"pytest must be at least 8.0: pytest>=8.0. You have pytest{''.join(found['pytest'])}."
    assert found["requests"] == ("==", "2.31.0"), f"requests must have the exact version: requests==2.31.0. You have requests{''.join(found['requests'])}."
    assert len(found) == 3, f"The file must list exactly 3 packages. It lists {len(found)}."


def test_write_requirements(w, tmp_path):
    path = tmp_path / "requirements.txt"
    w.write_requirements(str(path))
    assert path.exists(), "write_requirements must make the file."
    text = path.read_text(encoding="utf-8")
    assert text == w.REQUIREMENTS, "The file must hold exactly the text of REQUIREMENTS."
    found, _ = validate(text)
    assert set(found) == {"pandas", "pytest", "requests"}


def test_parse_requirements(w):
    text = "# data tools\npandas>=2.0  # tables\n\npytest==8.3.4\nrequests\nduckdb<2\nnumpy~=1.26\n"
    want = {"pandas": ">=2.0", "pytest": "==8.3.4", "requests": "", "duckdb": "<2", "numpy": "~=1.26"}
    kit.same(w.parse_requirements, (text,), want, hint="Skip comment lines and empty lines. Cut the text after #.")
    kit.same(w.parse_requirements, ("",), {})
    kit.same(w.parse_requirements, ("# only a comment\n",), {})
    kit.same(w.parse_requirements, ("pandas>=2.0\n",), {"pandas": ">=2.0"})
    if w.REQUIREMENTS:
        assert kit.call(w.parse_requirements, w.REQUIREMENTS) == {"pandas": ">=2.0", "pytest": ">=8.0", "requests": "==2.31.0"}, (
            "parse_requirements must read your own REQUIREMENTS text correctly.")


def test_real_problem(w):
    if not hasattr(w, "over_target"):
        raise kit.NotWritten("NOT WRITTEN YET: write the function over_target yourself, with its def line (Step 6).")
    import datetime
    refs = [("R3", "2025-01-01"), ("R2", "2025-05-01"), ("R1", "2025-01-01"), ("R4", "2025-02-01"), ("R5", "2025-02-25")]
    for today, weeks in (("2025-07-01", 18), ("2025-07-01", 0), ("2025-01-01", 18), ("2026-03-09", 52)):
        end = datetime.date.fromisoformat(today)
        late = [((end - datetime.date.fromisoformat(d)).days, c) for c, d in refs]
        want = [(c, n // 7) for n, c in sorted(late, key=lambda x: (-x[0], x[1])) if n > weeks * 7]
        args = (refs, today) if weeks == 18 else (refs, today, weeks)
        kit.same(w.over_target, args, want)


def test_card():
    """The four card lines must not be empty. A person judges what they say."""
    text = WORK.read_text(encoding="utf-8")
    block = text.split("# CARD", 1)[1].split("# EXPLAIN", 1)[0] if "# CARD" in text else ""
    for label in ("Understand", "Plan", "Carry out", "Look back"):
        found = re.search(rf"^# {label}:[ \t]*(.*)$", block, re.MULTILINE)
        words = re.findall(r"[A-Za-z0-9']+", found.group(1)) if found else []
        assert len(words) >= 3, f"NOT WRITTEN YET: write the card line '# {label}:' in work.py (3 words or more, on that line)."


def test_explain_it_back():
    words = kit.explain_words(WORK)
    assert words >= 40, f"Write at least 40 words after # EXPLAIN: in work.py. You wrote {words}."
