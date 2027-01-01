"""Honest checks for the rehearsal file work.md (lesson 057).

    python tools/designkit_rehearse.py lessons/057-rehearse/work.md

The program counts words, numbers and the words I and we. It reads the times that you write down, but it cannot measure them.
It CANNOT tell whether a story is true or well told. A teacher or a peer must listen to it.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from designkit_common import PLACEHOLDER, NotWritten, md_sections, strip_html_comments, words  # noqa: E402
from designkit_story import FILLER, i_we, numbers_in  # noqa: E402

THEMES = ["Feedback", "Conflict", "Failure", "Freedom"]
TWO_MIN_WORDS = (150, 320)
THIRTY_WORDS = (45, 90)
TWO_MIN_SECONDS = (80, 135)
THIRTY_SECONDS = (20, 40)
ANSWER_MIN = 25
QUESTION_MIN = 5
EXPLAIN_MIN = 30
QUESTIONS = 3
NEEDED = ([f"{t} two-minute" for t in THEMES] + [f"{t} thirty-second" for t in THEMES]
          + [f"{kind} {i}" for i in range(1, QUESTIONS + 1) for kind in ("Question", "Answer")]
          + ["Spoken times", "Explain it back"])


def read(path):
    return strip_html_comments(Path(path).read_text(encoding="utf-8"))


def parse(path):
    text = read(path)
    if PLACEHOLDER in text:
        raise NotWritten(f"{PLACEHOLDER}: {len(re.findall(PLACEHOLDER, text))} place(s) in work.md still hold the template text.")
    return dict(md_sections(text))


def count(text):
    return len(words(text))


def times(body):
    """Return {label: seconds} from lines like '- Feedback two-minute: 118 seconds'."""
    out = {}
    for m in re.finditer(r"^\s*[-*]\s*([A-Za-z]+ (?:two-minute|thirty-second))\s*:\s*(\d+(?:\.\d+)?)", body, re.MULTILINE):
        out[m.group(1)] = float(m.group(2))
    return out


def similarity(a, b):
    sa, sb = set(w.lower() for w in words(a)), set(w.lower() for w in words(b))
    return len(sa & sb) / max(1, len(sa | sb))


def report(path):
    text = read(path)
    found = dict(md_sections(text))

    def n(name):
        body = found.get(name, "")
        return 0 if (PLACEHOLDER in body or name not in found) else count(body)
    for t in THEMES:
        a, b = f"{t} two-minute", f"{t} thirty-second"
        print(f"{a:<24}{n(a):>4} words  (must be {TWO_MIN_WORDS[0]} to {TWO_MIN_WORDS[1]})")
        print(f"{b:<24}{n(b):>4} words  (must be {THIRTY_WORDS[0]} to {THIRTY_WORDS[1]})")
    for i in range(1, QUESTIONS + 1):
        print(f"{'Answer ' + str(i):<24}{n('Answer ' + str(i)):>4} words  (needs {ANSWER_MIN})")
    print("The program cannot hear you. Time yourself with a clock. A teacher or a peer must listen.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    report(sys.argv[1])
