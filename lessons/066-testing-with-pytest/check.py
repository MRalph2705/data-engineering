"""Check for lesson 066. Run it with: python go.py check"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import pybasics_kit as kit  # noqa: E402
import testlesson_kit as tk  # noqa: E402

WORK = Path(__file__).parent / "work.py"
D = "2026-03-01 "


@pytest.fixture(scope="module")
def w():
    return kit.load_work(WORK)


def need(w, *names):
    for name in names:
        if not hasattr(w, name):
            raise kit.NotWritten(f"NOT WRITTEN YET: {name}. Write it in work.py.")


def test_step1_and_2(w):
    need(w, "wait_minutes", "test_wait_minutes")
    kit.same(w.wait_minutes, (D + "09:00", D + "09:45"), 45)
    kit.same(w.wait_minutes, (D + "09:00", D + "09:00"), 0)
    kit.same(w.wait_minutes, (D + "23:00", "2026-03-02 01:00"), 120, hint="Use the date and the time.")
    tk.passes(WORK, "test_wait_minutes")
    tk.must_fail(WORK, "test_wait_minutes",
                 "def wait_minutes(a, b):\n    return (int(b[11:13]) * 60 + int(b[14:16]) - int(a[11:13]) * 60 - int(a[14:16]))",
                 "the code ignores the date, so a wait past midnight is wrong")
    need(w, "test_leave_before_arrive")
    with pytest.raises(ValueError, match="leave is before arrive"):
        w.wait_minutes(D + "10:00", D + "09:00")
    tk.passes(WORK, "test_leave_before_arrive")
    tk.must_fail(WORK, "test_leave_before_arrive", "def wait_minutes(a, b):\n    return 60", "a bad pair of times gives no error")


def test_step3(w):
    need(w, "met_target", "test_met_target")
    for minutes, want in ((0, True), (240, True), (241, False)):
        kit.same(w.met_target, (minutes,), want)
    tk.passes(WORK, "test_met_target")
    tk.must_fail(WORK, "test_met_target", "def met_target(m):\n    return m < 240", "240 minutes counts as a miss")
    tk.must_fail(WORK, "test_met_target", "def met_target(m):\n    return m <= 241", "241 minutes counts as a pass")


def test_step4(w):
    need(w, "split_rows", "test_split_rows")
    ok = {"id": 7, "arrive": D + "10:00", "leave": D + "11:00"}
    back = {"id": 8, "arrive": D + "12:00", "leave": D + "11:00"}
    none = {"id": 9, "arrive": D + "12:00", "leave": None}
    fixed = {"id": 8, "arrive": D + "10:00", "leave": D + "11:00"}
    got = w.split_rows([ok, back, none, dict(ok), fixed])
    assert got == ([ok, fixed], [(8, "bad time"), (9, "bad time"), (7, "duplicate")]), (
        f"split_rows gives {got}. A rejected row does not count as seen. Keep the order of the rows.")
    tk.passes(WORK, "test_split_rows")
    keep = "_real = split_rows\n"
    tk.must_fail(WORK, "test_split_rows", keep + "def split_rows(rows):\n    return rows, []", "bad rows and duplicates go through")
    tk.must_fail(WORK, "test_split_rows", keep + "def split_rows(rows):\n    return _real(rows)[0], []",
                 "rejected rows disappear with no record")


def test_step5(w, tmp_path):
    need(w, "save_new", "test_save_new_twice")
    path = tmp_path / "s.json"
    assert w.save_new(path, [{"id": 5}]) == 1, "The first save of one row must return 1."
    assert w.save_new(path, [{"id": 5}, {"id": 6}, {"id": 6}]) == 1, "Only id 6 is new, and it counts one time."
    assert [r["id"] for r in json.loads(path.read_text())] == [5, 6], "The file must hold ids 5 and 6."
    tk.passes(WORK, "test_save_new_twice")
    tk.must_fail(WORK, "test_save_new_twice",
                 "def save_new(path, rows):\n    import json, pathlib\n    p = pathlib.Path(path)\n"
                 "    old = json.loads(p.read_text()) if p.exists() else []\n"
                 "    p.write_text(json.dumps(old + list(rows)))\n    return len(rows)",
                 "a second run adds the same rows again")


def test_explain_it_back():
    words = kit.explain_words(WORK)
    assert words >= 40, f"Write at least 40 words after # EXPLAIN: in work.py. You wrote {words}."
