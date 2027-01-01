"""Check for lesson 010. Run it with: python go.py check"""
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


def test_last_item_and_middle(w):
    for items in ([70, 85, 90], [5, 6], ["a", "b", "c", "d"], [9]):
        kit.same(w.last_item, (items,), items[-1], hint="Use a negative index.")
    kit.same(w.middle, ([70, 85, 90],), [85], hint="Use a slice that skips the first and the last item.")
    kit.same(w.middle, (["a", "b", "c", "d"],), ["b", "c"])
    kit.same(w.middle, ([1, 2],), [])


def test_with_item_does_not_change_the_input(w):
    original = [3, 1, 2]
    got = kit.call(w.with_item, original, 9)
    assert got == [3, 1, 2, 9], f"with_item([3, 1, 2], 9) must give [3, 1, 2, 9] but gives {got!r}."
    assert original == [3, 1, 2], f"with_item changed the list that it received. It is now {original!r}. Copy the list first."
    assert got is not original, "with_item must return a NEW list, not the same list."
    again = kit.call(w.with_item, [], "x")
    assert again == ["x"], f"with_item([], 'x') must give ['x'] but gives {again!r}."


def test_sorted_desc_does_not_change_the_input(w):
    original = [3, 1, 2, 9]
    got = kit.call(w.sorted_desc, original)
    assert got == [9, 3, 2, 1], f"sorted_desc([3, 1, 2, 9]) must give [9, 3, 2, 1] but gives {got!r}."
    assert original == [3, 1, 2, 9], f"sorted_desc changed the list that it received. It is now {original!r}. Use sorted(), not .sort()."
    kit.same(w.sorted_desc, (["b", "c", "a"],), ["c", "b", "a"])


def test_average_spread_is_known(w):
    for numbers in ([70, 85, 90, 55], [60, 80, 100], [4], [1, 2]):
        kit.same(w.average, (numbers,), sum(numbers) / len(numbers), hint="Divide the sum by the count.")
        kit.same(w.spread, (numbers,), max(numbers) - min(numbers))
    assert kit.call(w.is_known, [70, 85, 90], 85) is True, "is_known([70, 85, 90], 85) must give True."
    assert kit.call(w.is_known, [70, 85, 90], 99) is False, "is_known([70, 85, 90], 99) must give False."


def test_tuples(w):
    kit.same(w.min_max, ([3, 1, 2],), (1, 3), hint="Return a tuple: (smallest, biggest).")
    kit.same(w.min_max, ([7],), (7, 7))
    kit.same(w.swap, (("a", "b"),), ("b", "a"))
    kit.same(w.swap, ((1, 2),), (2, 1))
    kit.same(w.describe_row, (("Ann", 31),), "Ann is 31")
    kit.same(w.describe_row, (("Raj", 28),), "Raj is 28")


def test_list_of_rows(w):
    rows = [("Ann", 31), ("Raj", 28), ("Eve", 45)]
    for position, row in enumerate(rows):
        kit.same(w.name_at, (rows, position), row[0], hint="rows[0] is a whole row. You want one item of that row.")
    kit.same(w.name_at, (rows, -1), "Eve")


def test_real_problem(w):
    if not hasattr(w, "top_two"):
        raise kit.NotWritten("NOT WRITTEN YET: write the function top_two yourself, with its def line (Step 5).")
    for data in ([4, 9, 2, 7], [5, 5], [1, 2, 3], [10, 0, 10, 3, 3]):
        before = list(data)
        s = sorted(data, reverse=True)
        kit.same(w.top_two, (data,), (s[:2], sum(s[2:])))
        assert data == before, "top_two must not change the list that it receives."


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
