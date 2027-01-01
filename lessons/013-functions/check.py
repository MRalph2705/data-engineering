"""Check for lesson 013. Run it with: python go.py check"""
import inspect
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import pybasics_kit as kit  # noqa: E402

WORK = Path(__file__).parent / "work.py"


@pytest.fixture(scope="module")
def w():
    return kit.load_work(WORK)


def quiet(capsys, fn, *args, **kwargs):
    """Call fn and fail if it prints."""
    got = kit.call(fn, *args, **kwargs)
    printed = capsys.readouterr().out
    assert printed == "", f"{fn.__name__} printed {printed!r}. A function must return its answer, not print it."
    return got


def test_def_and_return(w, capsys):
    kit.same(w.double, (4,), 8)
    kit.same(w.double, (2.5,), 5.0)
    kit.same(w.double, ("ab",), "abab")
    kit.same(w.full_name, ("Ann", "Lee"), "Ann Lee")
    assert capsys.readouterr().out == "", "double and full_name must not print."


def test_return_not_print(w, capsys):
    assert quiet(capsys, w.add_tax, 100, 0.2) == 120.0, "add_tax(100, 0.2) must return 120.0."
    kit.same(w.add_tax, (50, 0.1), 55.0)
    kit.same(w.add_tax, (19.99, 0.2), round(19.99 * 1.2, 2))
    capsys.readouterr()
    got = quiet(capsys, w.report_line, 100, 0.2)
    assert got == "Price with tax: 120.00", f"report_line(100, 0.2) must return 'Price with tax: 120.00' but returns {got!r}."
    kit.same(w.report_line, (50, 0.1), "Price with tax: 55.00")


def test_default_values(w):
    kit.same(w.price_with_tax, (100,), 120.0, hint="The default rate is 0.2.")
    kit.same(w.price_with_tax, (100, 0.1), 110.0)
    kit.same(w.price_with_tax, (100,), 150.0, kwargs={"rate": 0.5})
    assert inspect.signature(w.price_with_tax).parameters["rate"].default == 0.2, "The parameter rate must have the default value 0.2."
    kit.same(w.greet, ("Ann",), "Hello, Ann")
    kit.same(w.greet, ("Ann", "Hi"), "Hi, Ann")
    kit.same(w.greet, ("Ann",), "Hey, Ann", kwargs={"greeting": "Hey"})


def test_no_shared_list_default(w):
    assert inspect.signature(w.add_to).parameters["bucket"].default is None, \
        "The default value of bucket must be None. A list as a default value is shared between calls."
    kit.same(w.add_to, ("a",), ["a"])
    kit.same(w.add_to, ("b",), ["b"], hint="The second call must not remember the first call.")
    base = ["x"]
    kit.same(w.add_to, ("c", base), ["x", "c"])
    assert base == ["x"], "add_to changed the list that it received. Return a new list."


def test_first_doc_line(w):
    def with_doc():
        """First line.

        More text.
        """

    def without_doc():
        pass

    kit.same(w.first_doc_line, (with_doc,), "First line.")
    assert kit.call(w.first_doc_line, without_doc) == "", "A function with no docstring must give an empty text."
    kit.same(w.first_doc_line, (len,), "Return the number of items in a container.")


def test_small_functions(w, capsys):
    assert quiet(capsys, w.normalize, "  The CAT ") == "the cat"
    assert quiet(capsys, w.count_words, "  The cat SAT  ") == 3
    kit.same(w.count_words, ("",), 0)
    kit.same(w.average_word_length, ("aa bbbb",), 3.0)
    kit.same(w.average_word_length, ("the cat sat on it",), round(13 / 5, 2))
    kit.same(w.average_word_length, ("   ",), 0)


def test_docstrings(w):
    for name in ("add_tax", "report_line", "price_with_tax", "greet", "add_to", "normalize", "count_words"):
        doc = inspect.getdoc(getattr(w, name)) or ""
        words = re.findall(r"[A-Za-z0-9']+", doc)
        assert len(words) >= 3, f"{name} needs a docstring of 3 words or more. Write it in triple quotes on the first line of the body."


def test_real_problem(w):
    if not hasattr(w, "site_report"):
        raise kit.NotWritten("NOT WRITTEN YET: write the function site_report yourself, with its def line (Step 7).")
    def line(name, values, limit):
        if not values:
            return f"{name}: no patients"
        k = len([m for m in values if m <= limit])
        return f"{name}: {k / len(values) * 100:.1f}% ({k} of {len(values)})"

    for sites, limit in (({"B": [100, 300], "A": [10, 20, 500], "C": []}, 240), ({"Z": [5] * 100, "A": [900]}, 240),
                         ({}, 240), ({"A": [10, 61]}, 60)):
        want = [line(n, sites[n], limit) for n in sorted(sites)]
        want.append(line("ALL", [m for v in sites.values() for m in v], limit))
        args = (sites,) if limit == 240 else (sites, limit)
        kit.same(w.site_report, args, want)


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
