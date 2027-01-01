"""Check for lesson 009. Run it with: python go.py check"""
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


def test_line_total_and_add_money(w):
    for price, quantity in ((2.5, 4), (3, 3), (0.5, 10), (7, 0)):
        kit.same(w.line_total, (price, quantity), price * quantity)
    kit.same(w.add_money, (0.1, 0.2), 0.3, hint="Use round(a + b, 2) because floats are not exact.")
    kit.same(w.add_money, (1.25, 2.5), 3.75)
    kit.same(w.add_money, (10, 5), 15)


def test_whole_boxes_and_left_over(w):
    for items, size in ((25, 10), (7, 10), (30, 10), (100, 7), (0, 5)):
        kit.same(w.whole_boxes, (items, size), items // size, hint="Use the operator //.")
        kit.same(w.left_over, (items, size), items % size, hint="Use the operator %.")
    got = w.whole_boxes(25, 10)
    assert isinstance(got, int), f"whole_boxes(25, 10) must give a whole number (int). It gives {got!r}. Use // and not /."


def test_receipt_line(w):
    kit.same(w.receipt_line, ("Tea", 3, 3.5), "Tea x 3 = 10.50", hint="Write the total with 2 decimal places: {total:.2f}.")
    kit.same(w.receipt_line, ("Cake", 1, 2), "Cake x 1 = 2.00")
    kit.same(w.receipt_line, ("Jam", 12, 0.99), f"Jam x 12 = {12 * 0.99:.2f}")


def test_slices_and_len(w):
    for code in ("ORD-2024-0017", "ORD-2031-9999", "ORD-1999-0001"):
        kit.same(w.order_year, (code,), code.split("-")[1], hint="The year has 4 characters. Use a slice such as text[4:8].")
        kit.same(w.last_four, (code,), code.split("-")[2])
        kit.same(w.code_length, (code,), len(code))
    kit.same(w.code_length, ("",), 0)


def test_strip_title_split(w):
    kit.same(w.clean_city, ("  london ",), "London", hint="strip() removes the spaces. title() makes the capital letters.")
    kit.same(w.clean_city, ("new york",), "New York")
    kit.same(w.clean_city, ("PARIS",), "Paris")
    line = "a, b ,c"
    kit.same(w.field_count, (line,), 3)
    kit.same(w.field_count, ("x",), 1)
    assert w.get_field(line, 0) == "a", f"get_field({line!r}, 0) must give 'a' but gives {w.get_field(line, 0)!r}."
    kit.same(w.get_field, (line, 1), "b", hint="Split on the comma. Then remove the spaces with strip().")
    kit.same(w.get_field, ("ann, 31 ,UK", 2), "UK")


def test_real_problem(w):
    if not hasattr(w, "site_label"):
        raise kit.NotWritten("NOT WRITTEN YET: write the function site_label yourself, with its def line (Step 7).")
    for raw, want in (("  north east |2024-03-07 ", "North East (2024)"), ("leeds|2025-11-30", "Leeds (2025)"),
                      (" HULL | 1999-01-02", "Hull (1999)")):
        kit.same(w.site_label, (raw,), want)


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
