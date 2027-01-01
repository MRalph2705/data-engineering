"""Honest checks for a behavioural story written in work.md (lessons 052 to 057).

    python tools/designkit_story.py lessons/052-star-method/work.md

The program prints a report. The checks count words, numbers and the words I and we.
The checks CANNOT tell whether a story is true or whether it is good. A teacher or a peer must read it.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from designkit_common import PLACEHOLDER, NotWritten, md_sections, strip_html_comments, words  # noqa: E402

SECTIONS = ["Situation", "Task", "Action", "Result", "Lesson"]
MIN_WORDS = {"Situation": 20, "Task": 10, "Action": 50, "Result": 15, "Lesson": 12}
TOTAL_RANGE = (150, 320)
LESSON_MIN = 12
FILLER = re.compile(r"\b(todo|tbd|lorem ipsum|insert here|your story here|write here|xxx+|placeholder)\b|\[[^\]]*\]|<[^>]+>", re.IGNORECASE)
I_WORDS = re.compile(r"\bI(?:['’](?:m|ve|d|ll))?\b")
WE_WORDS = re.compile(r"\b(we|we're|we've|we'll|we'd|our|ours)\b", re.IGNORECASE)
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")


def read_text(path):
    return Path(path).read_text(encoding="utf-8")


def parse_story(path):
    """Return {heading: body}. Raise NotWritten if the template text is still there."""
    raw = read_text(path)
    text = strip_html_comments(raw)
    if PLACEHOLDER in text:
        count = len(re.findall(PLACEHOLDER, text))
        raise NotWritten(f"{PLACEHOLDER}: {count} place(s) in work.md still hold the template text. Replace each one with your own words.")
    return dict(md_sections(text))


def need_sections(found, names):
    missing = [n for n in names if n not in found]
    assert not missing, f"work.md has no heading '## {missing[0]}'. Keep every heading of the template, spelled the same."


def count(text):
    return len(words(text))


def check_filler(found, names):
    for name in names:
        match = FILLER.search(found[name])
        assert not match, f"The section '{name}' still holds placeholder-like text: '{match.group(0)[:30]}'. Replace it with your own words."
    for name in names:
        rep = re.search(r"\b(\w+)(?:\s+\1\b){2,}", found[name], re.IGNORECASE)
        assert not rep, f"The section '{name}' repeats the word '{rep.group(1)}' 3 times in a row. Write real sentences."
    joined = " ".join(found[n] for n in names).lower().split()
    if len(joined) >= 30:
        ratio = len(set(joined)) / len(joined)
        assert ratio >= 0.4, f"Only {ratio:.0%} of your words are different. A real story does not repeat the same words."


def check_min_words(found, minimums):
    for name, minimum in minimums.items():
        got = count(found[name])
        assert got >= minimum, f"The section '{name}' has {got} words. It needs at least {minimum}."


def check_total(found, names, low, high):
    total = sum(count(found[n]) for n in names)
    assert low <= total <= high, f"The story has {total} words. It must have {low} to {high} words."


def numbers_in(text):
    return NUMBER.findall(text)


def check_result_numbers(found, minimum=1):
    got = numbers_in(found["Result"])
    assert len(got) >= minimum, f"The Result has {len(got)} number(s). It needs at least {minimum}. Add a count, a time, a percentage or a money amount."


def i_we(text):
    return len(I_WORDS.findall(text)), len(WE_WORDS.findall(text))


def check_i_over_we(text, label="Action"):
    i, we = i_we(text)
    assert i > we, f"In the {label} you wrote I {i} times and we or our {we} times. Show what YOU did: use I more than we."


def check_lesson(found, minimum=LESSON_MIN):
    got = count(found["Lesson"])
    assert got >= minimum, f"The Lesson has {got} words. It needs at least {minimum}. Say what you do differently now."


def report(path, result_numbers=1):
    """Print the numbers for one story file. Never raises: template text counts as zero words."""
    text = strip_html_comments(read_text(path))
    found = dict(md_sections(text))
    total = 0
    for name in SECTIONS:
        body = found.get(name, "")
        n = 0 if (PLACEHOLDER in body or name not in found) else count(body)
        total += n
        status = "ok" if n >= MIN_WORDS[name] else f"needs {MIN_WORDS[name]}"
        print(f"{name:<10}{n:>4} words   ({status})")
    low, high = TOTAL_RANGE
    print(f"{'Total':<10}{total:>4} words   (must be {low} to {high})")
    result = found.get("Result", "")
    nums = 0 if PLACEHOLDER in result else len(numbers_in(result))
    print(f"Numbers in the Result: {nums}   (needs {result_numbers})")
    action = found.get("Action", "")
    i, we = (0, 0) if PLACEHOLDER in action else i_we(action)
    print(f"In the Action: I {i}, we or our {we}   (I must be more)")
    print(f"Spoken time: about {total / 140 * 60:.0f} seconds at 140 words a minute")
    print("The program cannot judge if your story is true or good. A teacher or a peer must read it.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    report(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1)
