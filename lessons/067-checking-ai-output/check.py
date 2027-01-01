"""Check for lesson 067. Run it with: python go.py check"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import pybasics_kit as kit  # noqa: E402
import testlesson_kit as tk  # noqa: E402

WORK = Path(__file__).parent / "work.py"


@pytest.fixture(scope="module")
def w():
    return kit.load_work(WORK)


def need(w, *names):
    for name in names:
        if not hasattr(w, name):
            raise kit.NotWritten(f"NOT WRITTEN YET: {name}. Write it in work.py.")


def catches(name, fault):
    """The student's test must pass on the student's function and fail on the ai_ function."""
    test = "test_" + name
    tk.passes(WORK, test)
    tk.must_fail(WORK, test, f"{name} = ai_{name}", fault)


def test_step1(w):
    need(w, "HAND_AVERAGE", "average_wait", "test_average_wait")
    assert w.HAND_AVERAGE == 15.0, "HAND_AVERAGE is not right. A missing wait is unknown. It is not 0 minutes."
    kit.same(w.average_wait, ([10, None, 20],), 15.0)
    kit.same(w.average_wait, ([0, 10],), 5.0, hint="A wait of 0 is a real value.")
    assert w.average_wait([]) is None and w.average_wait([None]) is None, "With no known wait, return None."
    catches("average_wait", "a missing wait counts as 0")


def test_step2(w):
    need(w, "clinic_totals", "test_clinic_totals")
    clinics = [{"code": "B", "name": "Ear"}, {"code": "B", "name": "Ear"}, {"code": "C", "name": "Skin"}]
    visits = [{"code": "B", "minutes": 10}, {"code": "B", "minutes": 20}, {"code": "Q", "minutes": 7}]
    kit.same(w.clinic_totals, (visits, clinics), {"Ear": 30, "Unknown": 7}, hint="Each visit counts one time.")
    catches("clinic_totals", "a duplicate lookup row doubles the total")


def test_step3(w):
    need(w, "month_of", "test_month_of")
    kit.same(w.month_of, ("31/01/2026",), 1)
    kit.same(w.month_of, ("01/12/2026",), 12, hint="The day comes first in this data.")
    with pytest.raises(ValueError):
        w.month_of("31/02/2026")
    catches("month_of", "the code reads the day as the month")


def test_step4(w):
    need(w, "unique_codes", "test_unique_codes")
    kit.same(w.unique_codes, (["c", "C ", None, "  ", "a"],), ["A", "C"])
    catches("unique_codes", "the method does not exist for a list")


def test_explain_it_back():
    words = kit.explain_words(WORK)
    assert words >= 40, f"Write at least 40 words after # EXPLAIN: in work.py. You wrote {words}."
