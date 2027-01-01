"""Check for lesson 011. Run it with: python go.py check"""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import pybasics_kit as kit  # noqa: E402

WORK = Path(__file__).parent / "work.py"
PRICES = {"tea": 3, "cake": 5, "jam": 4}


@pytest.fixture(scope="module")
def w():
    return kit.load_work(WORK)


def test_price_of_and_with_price(w):
    kit.same(w.price_of, (PRICES, "cake"), 5)
    kit.same(w.price_of, (PRICES, "milk"), 0, hint="A missing item must give 0. Use prices.get(item, 0).")
    original = dict(PRICES)
    got = kit.call(w.with_price, original, "milk", 2)
    assert got == {"tea": 3, "cake": 5, "jam": 4, "milk": 2}, f"with_price must add milk: 2. It gives {got!r}."
    assert original == PRICES, f"with_price changed the dict that it received. It is now {original!r}. Copy the dict first."
    again = kit.call(w.with_price, original, "tea", 9)
    assert again["tea"] == 9 and original["tea"] == 3, "with_price must change the price in the NEW dict only."


def test_keys_values_items(w):
    kit.same(w.total_value, (PRICES,), 12)
    kit.same(w.total_value, ({},), 0)
    kit.same(w.item_names, (PRICES,), ["cake", "jam", "tea"], hint="Return a list in alphabetical order.")
    kit.same(w.price_list, (PRICES,), [("cake", 5), ("jam", 4), ("tea", 3)], hint="A list of (item, price) tuples, sorted.")


def test_count_items(w):
    items = ["UK", "FR", "UK", "ES", "UK"]
    want = {}
    for x in items:
        want[x] = want.get(x, 0) + 1
    kit.same(w.count_items, (items,), want, hint="Start with an empty dict. Add 1 for each item.")
    kit.same(w.count_items, ([],), {}, hint="An empty list must give an empty dict.")
    words = "the cat and the dog and the bird".split()
    kit.same(w.count_items, (words,), {"the": 3, "cat": 1, "and": 2, "dog": 1, "bird": 1})
    original = ["a", "b", "a"]
    kit.call(w.count_items, original)
    assert original == ["a", "b", "a"], "count_items must not change the list that it receives."


def test_sets(w):
    kit.same(w.unique_sorted, ([3, 1, 3, 2, 1],), [1, 2, 3], hint="Use sorted(set(items)).")
    kit.same(w.unique_sorted, (["b", "a", "b"],), ["a", "b"])
    kit.same(w.unique_sorted, ([],), [])
    kit.same(w.new_ids, ([1, 2, 3], [2, 3, 4, 5, 5]), [4, 5], hint="Subtract the old set from the new set.")
    kit.same(w.new_ids, ([1, 2], [1, 2]), [])
    kit.same(w.in_both, ([1, 2, 3, 3], [3, 2, 9]), [2, 3])
    kit.same(w.in_both, (["a"], ["b"]), [])


def test_real_problem(w):
    if not hasattr(w, "list_changes"):
        raise kit.NotWritten("NOT WRITTEN YET: write the function list_changes yourself, with its def line (Step 5).")
    for old, now in ((["A1", "A2", "A2", "A3"], ["A2", "A3", "A4"]), ([], ["B", "A"]), (["x"], []), (["q", "q"], ["q", "q"])):
        want = {"new": sorted(set(now) - set(old)), "gone": sorted(set(old) - set(now)), "stayed": len(set(old) & set(now))}
        kit.same(w.list_changes, (old, now), want)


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
