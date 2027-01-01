"""Check for lesson 012. Run it with: python go.py check"""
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


def test_if_elif_else(w):
    for amount, want in ((0, "small"), (9.99, "small"), (10, "medium"), (50, "medium"), (99, "medium"), (100, "large"), (5000, "large")):
        kit.same(w.size_label, (amount,), want, hint="Below 10 is small. Below 100 is medium. The rest is large.")
    kit.same(w.safe_divide, (10, 4), 2.5)
    kit.same(w.safe_divide, (10, 0), 0, hint="When b is 0, return 0. Test b before you divide.")
    kit.same(w.safe_divide, (0, 5), 0)


def test_is_valid_order(w):
    for status in ("paid", "shipped", "cancelled", "returned"):
        for quantity in (-1, 0, 1, 7):
            want = status in ("paid", "shipped") and quantity > 0
            got = kit.call(w.is_valid_order, status, quantity)
            assert got is want, f"is_valid_order({status!r}, {quantity}) must give {want} but gives {got!r}."


def test_for_loops(w):
    for n in (0, 1, 4, 10, 100):
        kit.same(w.sum_to, (n,), n * (n + 1) // 2, hint="range(1, n + 1) gives 1 up to n.")
    numbers = [4, 12, 7, 20, 10]
    kit.same(w.total_over, (numbers, 10), 32, hint="Only numbers that are BIGGER than 10 count. 10 itself does not count.")
    kit.same(w.count_over, (numbers, 10), 2)
    kit.same(w.total_over, ([], 1), 0)
    kit.same(w.count_over, ([1, 2], 5), 0)
    kit.same(w.total_over, ([-5, -1, 3], -2), 2)


def test_while_loops(w):
    for n in (1, 7, 9, 10, 99, 100, 12345, 10 ** 9):
        kit.same(w.digits_in, (n,), len(str(n)), hint="Divide by 10 with // until the number is 0. Count the rounds.")
    kit.same(w.days_to_reach, (100, 0.10, 200), 8)
    kit.same(w.days_to_reach, (100, 0.5, 1000), 6)
    kit.same(w.days_to_reach, (50, 1.0, 50), 0, hint="If the start is already at the target, no day is needed.")
    kit.same(w.days_to_reach, (1, 1.0, 1000), 10)


def test_enumerate_and_zip(w):
    kit.same(w.numbered, (["Ann", "Raj", "Eve"],), ["1. Ann", "2. Raj", "3. Eve"], hint="enumerate(items, start=1) counts from 1.")
    kit.same(w.numbered, ([],), [])
    kit.same(w.pairs_to_dict, (["a", "b", "c"], [1, 2, 3]), {"a": 1, "b": 2, "c": 3})
    kit.same(w.pairs_to_dict, (["a", "b", "c"], [1, 2]), {"a": 1, "b": 2}, hint="zip stops at the shorter list.")
    kit.same(w.positions_of, (["a", "b", "a", "c", "a"], "a"), [0, 2, 4])
    kit.same(w.positions_of, (["a", "b"], "z"), [])


def test_comprehensions(w):
    numbers = [3, 1, 4, 1, 5, 9, 2, 6]
    kit.same(w.squares, (numbers,), [9, 1, 16, 1, 25, 81, 4, 36])
    kit.same(w.evens, (numbers,), [4, 2, 6])
    kit.same(w.evens, ([1, 3],), [])
    kit.same(w.clean_all, ([" ann ", "RAJ", "eve smith  "],), ["Ann", "Raj", "Eve Smith"])
    original = [1, 2, 3]
    kit.call(w.squares, original)
    assert original == [1, 2, 3], "squares must return a NEW list. It must not change the list that it receives."


def test_real_problem(w):
    if not hasattr(w, "four_hour_summary"):
        raise kit.NotWritten("NOT WRITTEN YET: write the function four_hour_summary yourself, with its def line (Step 6).")
    for data in ([30, 250, None, 240, -5], [], [None], [241, 0, 240], [1, 2, 3, 999]):
        good = [v for v in data if v is not None and v >= 0]
        within = len([v for v in good if v <= 240])
        want = {"seen": len(good), "within": within, "bad": len(data) - len(good),
                "percent": round(within / len(good) * 100, 1) if good else 0.0}
        kit.same(w.four_hour_summary, (data,), want)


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
