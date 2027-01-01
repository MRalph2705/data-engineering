"""Check for lesson 068. It reads the exam record in work.md.

It checks that the record is complete and that the release code fits the variant. It does not mark the exam.
"""
import hashlib
import re
from pathlib import Path

import pytest

WORK = Path(__file__).parent / "work.md"
CODE_HASHES = {
    "A": "175a7d49f1eb2aaabf8bbcf9c51cf2388cd132cef8daa1a37d26723b4cdb1146",
    "B": "82214c9f0b72b8bdc246bb76f014ce5094532bcd1a65c1bba268d41e7c31069d",
    "C": "d3756331384c8f6438da818a4f3cf4b037747fd786e060ec3542bdbac2bff6bc"
}
PARTS = ["Part A SQL check", "Part B Python check", "Part C tests", "Part D fault"]
SCORES = ["Score Understand", "Score Plan", "Score Correct", "Score Look back", "Score Explain and change"]


def record():
    out = {}
    for line in WORK.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) == 2:
            out[cells[0].split(" (")[0]] = cells[1].strip("`")
    return out


def value(name):
    got = record().get(name, "?")
    assert got not in ("?", ""), f"NOT WRITTEN YET: fill '{name}' in work.md after the exam, with your assessor."
    return got


def test_record_is_complete():
    assert value("Variant").upper() in CODE_HASHES, "The variant must be A, B or C."
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", value("Date")), "Write the date as YYYY-MM-DD."
    name = value("Assessor name")
    assert name.strip().lower() not in ("me", "self", "myself", "none"), "A second person must assess the exam."


def test_every_part_passed():
    for part in PARTS:
        assert value(part).upper() == "PASS", f"{part} is not PASS. Do the lessons that your assessor names, then take another variant."


def test_rubric():
    scores = []
    for name in SCORES:
        got = value(name)
        assert got in ("0", "1", "2", "3"), f"{name} must be 0, 1, 2 or 3."
        scores.append(int(got))
    assert 0 not in scores and sum(scores) >= 10, f"To pass: no score of 0, and 10 or more of 15. The total is {sum(scores)}."


def test_release_code():
    got = hashlib.sha256(value("Release code").encode()).hexdigest()
    assert got == CODE_HASHES[value("Variant").upper()], "The release code does not fit this variant. Ask your assessor."
