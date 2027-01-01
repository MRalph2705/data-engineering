"""Check for lesson 000. Run it with: py go.py check 000"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import pybasics_kit as kit  # noqa: E402

WORK = Path(__file__).parent / "work.py"


def test_1_first_tick():
    w = kit.load_work(WORK)
    try:
        got = w.first_tick()
    except NotImplementedError:
        raise kit.NotWritten("NOT WRITTEN YET: first_tick. Change the line in work.py, then press Ctrl+S.")
    assert got == "ready", f'first_tick() must give "ready". It gives {got!r}.'


def test_2_sql_server_line():
    line = getattr(kit.load_work(WORK), "SSMS_LINE", "").strip()
    assert line, "Step 2 is correct. Now do Step 3: paste the line from SSMS into SSMS_LINE in work.py."
    if line == "LATER":
        return  # no SQL Server yet; each SQL lesson still needs its own pass in SSMS
    assert not line.startswith("FAIL"), f"SQL Server said FAIL: {line!r}. This course needs SQL Server 2017 or newer."
    found = re.match(r"PASS setup version=(\d+) total=55$", line)
    assert found, f"SSMS_LINE must be the whole text from the column CopyThisLine. You have {line!r}."
    assert int(found.group(1)) >= 14, "The version number must be 14 (SQL Server 2017) or higher."


def test_3_card():
    text = WORK.read_text(encoding="utf-8")
    for name in ("UNDERSTAND", "PLAN", "CARRY OUT", "LOOK BACK"):
        found = re.search(rf"^# {name}:(.*)$", text, re.MULTILINE)
        words = len(found.group(1).split()) if found else 0
        assert words >= 4, f"Card line {name}: write at least 4 words. You wrote {words}."


def test_4_explain_it_back():
    words = kit.explain_words(WORK)
    assert words >= 8, f"After # EXPLAIN: write one or two sentences (8 words or more). You wrote {words}."
