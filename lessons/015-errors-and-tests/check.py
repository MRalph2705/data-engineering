"""Check for lesson 015. Run it with: python go.py check"""
import ast
import inspect
import re
import sys
import traceback
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import pybasics_kit as kit  # noqa: E402

WORK = Path(__file__).parent / "work.py"
BAD_LIST = ["$3.50", "$2.00", "oops"]


@pytest.fixture(scope="module")
def w():
    return kit.load_work(WORK)


def test_read_the_traceback(w):
    for name in ("ERROR_TYPE", "ERROR_FUNCTION", "CALLED_BY", "BAD_VALUE"):
        if getattr(w, name) is None:
            raise kit.NotWritten(f"NOT WRITTEN YET: {name} is still None. Run total_price({BAD_LIST}) and read the traceback from the bottom.")
    try:
        w.total_price(BAD_LIST)
    except Exception as error:  # the check wants to read this error
        frames = traceback.extract_tb(error.__traceback__)
        want = {"ERROR_TYPE": type(error).__name__, "ERROR_FUNCTION": frames[-1].name, "CALLED_BY": frames[-2].name}
        bad = next(t for t in BAD_LIST if not t.startswith("$"))
        want["BAD_VALUE"] = bad
    else:
        pytest.fail("total_price must fail for this list. Did you change the provided code? Restore parse_price and total_price.")
    hints = {"ERROR_TYPE": "The last line of the traceback starts with the error name.",
             "ERROR_FUNCTION": "Look at the LAST line that starts with File. It ends with 'in <name>'.",
             "CALLED_BY": "Look at the line that starts with File just above the last one.",
             "BAD_VALUE": "The last line of the traceback shows the text that Python could not read."}
    for name, value in want.items():
        got = getattr(w, name)
        assert got == value, f"{name} is {got!r} but must be {value!r}. {hints[name]}"


def test_safe_int(w):
    kit.same(w.safe_int, ("42",), 42)
    kit.same(w.safe_int, ("abc",), 0, hint="Catch ValueError and return the default.")
    kit.same(w.safe_int, ("",), 0)
    kit.same(w.safe_int, ("3.5", -1), -1, hint="int('3.5') is also a ValueError.")
    with pytest.raises(TypeError):
        w.safe_int(None)
    source = inspect.getsource(w.safe_int)
    assert "except:" not in source and "except Exception" not in source, (
        "Catch ValueError only. A bare except hides other faults. A None must still give a TypeError.")


def test_parse_prices(w):
    kit.same(w.parse_prices, (["$3.50", "oops", "$2"],), [3.5, 2.0], hint="Skip the texts that give a ValueError.")
    kit.same(w.parse_prices, ([],), [])
    kit.same(w.parse_prices, (["x", "y"],), [])


def test_percent(w):
    kit.same(w.percent, (1, 4), 25.0)
    kit.same(w.percent, (1, 3), 33.3)
    kit.same(w.percent, (0, 5), 0.0)
    with pytest.raises(ValueError, match="whole must not be 0"):
        w.percent(1, 0)


def test_check_age(w):
    for age in (0, 31, 120):
        kit.same(w.check_age, (age,), age)
    for age in (-1, 121, 500):
        with pytest.raises(ValueError, match="age must be between 0 and 120"):
            w.check_age(age)
    for age in ("31", 3.5, None):
        with pytest.raises(TypeError, match="age must be a whole number"):
            w.check_age(age)


def test_clamp(w):
    for value, want in ((-5, 0), (0, 0), (5, 5), (10, 10), (15, 10)):
        kit.same(w.clamp, (value, 0, 10), want)
    kit.same(w.clamp, (7, 5, 6), 6)


def student_tests(w):
    tree = ast.parse(WORK.read_text(encoding="utf-8"))
    names = [n.name for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
    asserts = {n.name: sum(isinstance(x, ast.Assert) for x in ast.walk(n)) for n in tree.body
               if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")}
    return names, asserts


def test_you_wrote_three_tests(w):
    names, asserts = student_tests(w)
    if not names:
        raise kit.NotWritten("NOT WRITTEN YET: write 3 functions whose names start with test_ at the bottom of work.py.")
    assert len(names) >= 3, f"You wrote {len(names)} test function(s). Write 3: below the range, above the range and inside the range."
    for name in names:
        assert asserts[name] >= 1, f"The test {name} has no assert line. A test needs at least one assert."
    for name in names:
        getattr(w, name)()


def test_your_tests_catch_bugs(w):
    names, _ = student_tests(w)
    if len(names) < 3:
        raise kit.NotWritten("NOT WRITTEN YET: write 3 test functions first.")
    mutants = {
        "a clamp that never raises a small value to low": lambda v, lo, hi: min(v, hi),
        "a clamp that never cuts a big value to high": lambda v, lo, hi: max(v, lo),
        "a clamp that does nothing": lambda v, lo, hi: v,
        "a clamp that always gives low": lambda v, lo, hi: lo,
        "a clamp that cuts to high minus 1": lambda v, lo, hi: max(lo, min(v, hi - 1)),
        "a clamp with low and high swapped": lambda v, lo, hi: max(hi, min(v, lo)),
    }
    real = w.clamp
    try:
        for label, mutant in mutants.items():
            w.clamp = mutant
            caught = False
            for name in names:
                try:
                    getattr(w, name)()
                except Exception:  # any failure counts as a caught bug
                    caught = True
                    break
            assert caught, (f"Your 3 tests did not find a bug: {label}. "
                            "Add a test or change a test so that this wrong clamp fails. Use values such as -5, 15 and 5.")
    finally:
        w.clamp = real


def test_real_problem(w):
    if not hasattr(w, "load_minutes"):
        raise kit.NotWritten("NOT WRITTEN YET: write the function load_minutes yourself, with its def line (Step 5).")
    import pytest
    kit.same(w.load_minutes, (["30", "x", "45", "-1"],), ([30, 45], [(2, "x"), (4, "-1")]))
    kit.same(w.load_minutes, ([],), ([], []))
    kit.same(w.load_minutes, (["0", " 7 ", "1.5"],), ([0, 7], [(3, "1.5")]))
    for bad in (["x", "y", "3"], ["-1"]):
        with pytest.raises(ValueError, match="too many bad rows"):
            w.load_minutes(bad)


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
