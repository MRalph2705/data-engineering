"""Checks for the design walkthrough in work.md (lesson 051).

    python tools/designkit_walkthrough.py lessons/051-design-walkthrough/work.md

The program prints a report. It checks the capacity arithmetic and that every section has content.
It CANNOT tell whether the design is good. A teacher or a peer must read it.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from designkit_common import PLACEHOLDER, NotWritten, md_sections, strip_html_comments, words  # noqa: E402

SECTIONS = ["Requirements", "Volumes", "Data model", "Ingestion", "Storage", "Processing", "Serving", "Failure handling", "Trade-offs", "Explain it back"]
MIN_WORDS = {"Requirements": 30, "Volumes": 20, "Data model": 60, "Ingestion": 30, "Storage": 30, "Processing": 30,
             "Serving": 30, "Failure handling": 30, "Trade-offs": 30, "Explain it back": 40}

GIVEN = {"dau": 5_000_000, "events_per_user": 40, "bytes_per_event": 500, "retention_days": 90,
         "peak_factor": 3, "compression": 5, "user_id_bytes": 8}
SECONDS_PER_DAY = 86_400


def expected():
    """label -> (right value, unit). Decimal units: 1 GB is 10^9 bytes, 1 TB is 10^12 bytes, 1 MB is 10^6 bytes."""
    g = GIVEN
    events_day = g["dau"] * g["events_per_user"]
    avg_rate = events_day / SECONDS_PER_DAY
    gb_day = events_day * g["bytes_per_event"] / 1e9
    tb_raw = gb_day * g["retention_days"] / 1e3
    return {
        "Events per day": (events_day, "events"),
        "Average events per second": (avg_rate, "events per second"),
        "Peak events per second": (avg_rate * g["peak_factor"], "events per second"),
        "Raw data per day": (gb_day, "GB"),
        "Raw data for the full retention": (tb_raw, "TB"),
        "Stored data after compression": (tb_raw / g["compression"], "TB"),
        "Memory for one exact set of user ids": (g["dau"] * g["user_id_bytes"] / 1e6, "MB"),
    }


TOLERANCE = 0.01   # 1 percent: the student can round


def read(path):
    return strip_html_comments(Path(path).read_text(encoding="utf-8"))


def parse(path):
    """Return {heading: body}. Raise NotWritten while the template text is there."""
    text = read(path)
    if PLACEHOLDER in text:
        raise NotWritten(f"{PLACEHOLDER}: {len(re.findall(PLACEHOLDER, text))} place(s) in work.md still hold the template text.")
    return dict(md_sections(text))


def parse_volumes(body):
    """Return {label: (number or None, working text)} from lines like '- Events per day: 200000000 (working: 5000000 x 40)'."""
    out = {}
    for label in expected():
        m = re.search(rf"^\s*[-*]\s*{re.escape(label)}\s*:\s*([0-9][0-9,]*(?:\.[0-9]+)?)(.*)$", body, re.MULTILINE | re.IGNORECASE)
        if m:
            work = re.search(r"working\s*:\s*([^)]*)", m.group(2), re.IGNORECASE)
            out[label] = (float(m.group(1).replace(",", "")), work.group(1).strip() if work else "")
    return out


def sizing_note(body):
    m = re.search(r"^\s*Sizing note\s*:\s*(.+(?:\n(?!\s*[-*]\s|\s*$).+)*)", body, re.MULTILINE | re.IGNORECASE)
    return m.group(1) if m else ""


def section_text_for_count(name, body):
    return sizing_note(body) if name == "Volumes" else body


def count(text):
    return len(words(text))


def report(path):
    text = read(path)
    found = dict(md_sections(text))
    for name in SECTIONS:
        body = found.get(name, "")
        n = 0 if (PLACEHOLDER in body or name not in found) else count(section_text_for_count(name, body))
        print(f"{name:<18}{n:>4} words   ({'ok' if n >= MIN_WORDS[name] else 'needs ' + str(MIN_WORDS[name])})")
    vols = {} if PLACEHOLDER in found.get("Volumes", PLACEHOLDER) else parse_volumes(found["Volumes"])
    for label, (right, unit) in expected().items():
        got = vols.get(label)
        if got is None:
            print(f"{label:<40} not written")
        else:
            print(f"{label:<40} {'ok' if abs(got[0] - right) <= TOLERANCE * right else 'WRONG'}")
    print("The program cannot judge if your design is good. A teacher or a peer must read it.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    report(sys.argv[1])
