"""Check for lesson 014. Run it with: python go.py check"""
import inspect
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import pybasics_kit as kit  # noqa: E402

WORK = Path(__file__).parent / "work.py"

CSV_TEXT = "order_id,region,quantity,price\n1,north,2,3.50\n2,south,1,10.00\n3,north,5,1.20\n4,east,3,2.00\n5,south,2,0.99\n"
WANT_ROWS = [
    {"order_id": 1, "region": "north", "quantity": 2, "price": 3.5},
    {"order_id": 2, "region": "south", "quantity": 1, "price": 10.0},
    {"order_id": 3, "region": "north", "quantity": 5, "price": 1.2},
    {"order_id": 4, "region": "east", "quantity": 3, "price": 2.0},
    {"order_id": 5, "region": "south", "quantity": 2, "price": 0.99},
]


def want_totals():
    """Expected totals, computed by a plain loop over the text (no csv module)."""
    totals = {}
    for line in CSV_TEXT.splitlines()[1:]:
        _, region, quantity, price = line.split(",")
        totals[region] = totals.get(region, 0) + int(quantity) * float(price)
    return {k: round(v, 2) for k, v in totals.items()}


@pytest.fixture(scope="module")
def w():
    return kit.load_work(WORK)


def test_write_and_read_lines(w, tmp_path):
    path = tmp_path / "lines.txt"
    w.write_lines(str(path), ["first", "", "caf\u00e9"])
    assert path.read_bytes() == b"first\n\ncaf\xc3\xa9\n", (
        f"write_lines must write each text and a newline, in utf-8. The file has {path.read_bytes()!r}.")
    kit.same(w.read_lines, (str(path),), ["first", "", "caf\u00e9"], hint="Remove the newline at the end of each line. Keep empty lines.")
    w.append_line(str(path), "last")
    assert path.read_bytes().endswith(b"caf\xc3\xa9\nlast\n"), "append_line must add a line at the end and keep the old lines. Use mode 'a'."
    w.write_lines(str(path), ["new"])
    kit.same(w.read_lines, (str(path),), ["new"], hint="write_lines must replace the old content. Use mode 'w'.")
    empty = tmp_path / "empty.txt"
    empty.write_text("", encoding="utf-8")
    kit.same(w.read_lines, (str(empty),), [])


def test_read_sales(w, tmp_path):
    path = tmp_path / "sales.csv"
    path.write_text(CSV_TEXT, encoding="utf-8", newline="")
    got = kit.call(w.read_sales, str(path))
    assert len(got) == 5, f"read_sales must give 5 rows. It gives {len(got)}. The header is not a row."
    assert got[0]["quantity"] == 2 and isinstance(got[0]["quantity"], int), (
        f"quantity must be an int (2). You have {got[0]['quantity']!r}. The csv module gives text. Use int().")
    assert isinstance(got[0]["price"], float), f"price must be a float. You have {got[0]['price']!r}. Use float()."
    assert got == WANT_ROWS, f"The first row must be {WANT_ROWS[0]!r}. You have {got[0]!r}."


def test_total_by_region(w):
    kit.same(w.total_by_region, (WANT_ROWS,), want_totals())
    kit.same(w.total_by_region, ([],), {})


def test_write_totals(w, tmp_path):
    import csv
    path = tmp_path / "totals.csv"
    w.write_totals(str(path), {"south": 11.98, "east": 6.0, "north": 13.0})
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert rows[0] == ["region", "total"], f"The first line must be the header region,total. You wrote {rows[0]!r}."
    assert [r[0] for r in rows[1:]] == ["east", "north", "south"], f"Sort the rows by region. You have {[r[0] for r in rows[1:]]!r}."
    assert [float(r[1]) for r in rows[1:]] == [6.0, 13.0, 11.98], "The totals are wrong. Write each total next to its region."
    assert all(len(r) == 2 for r in rows), "Each row must have exactly 2 values. Open the file with newline=\"\" so there are no blank rows."


def test_json_round_trip(w, tmp_path):
    path = tmp_path / "data.json"
    data = {"north": 13.0, "tags": ["a", "b"], "ok": True, "none": None}
    w.save_json(str(path), data)
    assert json.loads(path.read_text(encoding="utf-8")) == data, "save_json must write valid json to the file."
    kit.same(w.load_json, (str(path),), data)
    w.save_json(str(path), [1, 2, 3])
    kit.same(w.load_json, (str(path),), [1, 2, 3])


def test_csv_to_json(w, tmp_path):
    src, dst = tmp_path / "in.csv", tmp_path / "out.json"
    src.write_text(CSV_TEXT, encoding="utf-8", newline="")
    w.csv_to_json(str(src), str(dst))
    assert dst.exists(), "csv_to_json must write the json file."
    assert json.loads(dst.read_text(encoding="utf-8")) == want_totals(), f"The json file must hold {want_totals()!r}."


def test_with_open_is_used(w):
    for name in ("write_lines", "read_lines", "append_line", "read_sales", "write_totals", "save_json", "load_json"):
        source = inspect.getsource(getattr(w, name))
        assert "with " in source, f"{name} must use 'with open(...) as f:' so that Python closes the file for you."


def test_real_problem(w):
    if not hasattr(w, "split_rows"):
        raise kit.NotWritten("NOT WRITTEN YET: write the function split_rows yourself, with its def line (Step 5).")
    import csv
    import tempfile
    rows = [["P1", "35"], ["", "20"], ["P2", "abc"], ["P3", "-4"], ["P4", "0"], ["", "x"]]
    with tempfile.TemporaryDirectory() as tmp:
        src, good, bad = (Path(tmp) / n for n in ("in.csv", "good.csv", "bad.csv"))
        with open(src, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "minutes"])
            writer.writerows(rows)
        for _ in range(2):
            kit.same(w.split_rows, (str(src), str(good), str(bad)), (2, 4))
            with open(good, newline="", encoding="utf-8") as f:
                assert list(csv.reader(f)) == [["id", "minutes"], ["P1", "35"], ["P4", "0"]], "The good file is not right. Check the header and the rows."
            with open(bad, newline="", encoding="utf-8") as f:
                want = [["id", "minutes", "reason"], ["", "20", "no id"], ["P2", "abc", "bad minutes"], ["P3", "-4", "bad minutes"], ["", "x", "no id"]]
                assert list(csv.reader(f)) == want, "The bad file is not right. Check the header, the rows and the reasons."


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
