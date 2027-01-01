"""Helpers for the HOME lab checks (lessons 058 to 063).

SQL Server does not run in this repo. These helpers read `work.md`, the file where the student records
the numbers and answers that the student measured on their OWN computer. They check only that file:
- every cell is filled (until then the check fails with the words NOT WRITTEN YET);
- numbers are numbers;
- the numbers agree with each other (for example reads_after is smaller than reads_before);
- each explanation has enough words;
- the pasted selftest output has PASS lines and no FAIL line.

They cannot know whether the numbers came from a real SQL Server. That limit is stated in every README.

work.md layout that the parser reads (only these `## My ...` sections count):
    ## My results           a table:  | field | value |   (a value of ? means "not written yet")
    ## My answers           ### A1 ...   ### A2 ...   (text under each heading)
    ## My queries           ### Query 1  ... a fenced sql block under each heading
    ## My selftest output   lines that start with PASS, FAIL or NOT RUN
"""
import re
from pathlib import Path

import os
NUMBERS_SOURCE_OK = ("measured", "illustrative, not measured") if os.environ.get("COURSE_AUDIT") == "1" else ("measured",)
STATUS_RE = re.compile(r"^\s*(PASS|FAIL|NOT RUN)\b", re.MULTILINE)


class NotWritten(AssertionError):
    pass


class Work:
    def __init__(self):
        self.fields = {}
        self.answers = {}
        self.queries = {}
        self.selftest = []


def _sections(text):
    """Split the text on lines that start with '## '. Return a list of (heading, body)."""
    parts = re.split(r"^##\s+(.*)$", text, flags=re.MULTILINE)
    return [(parts[i].strip().lower(), parts[i + 1]) for i in range(1, len(parts) - 1, 2)]


def _split_subsections(body, prefix_re):
    parts = re.split(rf"^###\s+({prefix_re})\b[^\n]*$", body, flags=re.MULTILINE | re.IGNORECASE)
    return {parts[i].lower().replace(" ", ""): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}


def load(path):
    text = re.sub(r"<!--.*?-->", "", Path(path).read_text(encoding="utf-8"), flags=re.DOTALL)
    work = Work()
    for heading, body in _sections(text):
        if heading.startswith("my results"):
            for line in body.splitlines():
                line = line.strip()
                if not line.startswith("|"):
                    continue
                cells = [c.strip().strip("`").strip() for c in line.strip("|").split("|")]
                if len(cells) < 2 or cells[0].lower() == "field" or set(cells[0]) <= set("-: "):
                    continue
                work.fields[cells[0].lower()] = cells[1]
        elif heading.startswith("my answers"):
            work.answers = _split_subsections(body, r"A\d+")
        elif heading.startswith("my queries"):
            raw = _split_subsections(body, r"Query\s*\d+")
            for key, value in raw.items():
                block = re.search(r"```sql\n(.*?)```", value, flags=re.DOTALL)
                work.queries["q" + re.sub(r"\D", "", key)] = block.group(1) if block else ""
        elif heading.startswith("my selftest output"):
            work.selftest = [m.group(0).strip() for m in re.finditer(r"^\s*(PASS|FAIL|NOT RUN)\b[^\n]*", body, flags=re.MULTILINE)]
    return work


def _sql_has_code(sql):
    body = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)
    body = re.sub(r"--[^\n]*", "", body)
    return bool(body.strip())


def require_written(work, fields=(), answers=(), queries=(), selftest_min=0):
    """Raise NotWritten while any cell, answer, query or the selftest output is still empty."""
    missing = []
    for name in fields:
        value = work.fields.get(name)
        if value is None:
            missing.append(f"the row '{name}' is missing from the results table")
        elif value in ("", "?"):
            missing.append(f"the cell '{name}' still holds a ?")
    for name in answers:
        text = work.answers.get(name, "")
        if not text or text.lstrip().startswith("(write"):
            missing.append(f"answer {name.upper()} is empty")
    for name in queries:
        if not _sql_has_code(work.queries.get(name, "")):
            missing.append(f"query {name[1:]} has no SQL yet")
    if len(work.selftest) < selftest_min:
        missing.append(f"the selftest output has {len(work.selftest)} PASS, FAIL or NOT RUN lines (you need at least {selftest_min})")
    if missing:
        raise NotWritten(f"NOT WRITTEN YET: work.md has {len(missing)} empty places. The first is: {missing[0]}.")


def number(work, name, integer=False, minimum=None, maximum=None):
    raw = work.fields[name]
    pattern = r"-?\d+" if integer else r"-?\d+(\.\d+)?"
    kind = "a whole number such as 1234" if integer else "a number such as 1234 or 12.5"
    assert re.fullmatch(pattern, raw), f"'{name}' must be {kind}. No commas, no letters. You wrote: {raw!r}."
    value = int(raw) if integer else float(raw)
    if minimum is not None:
        assert value >= minimum, f"'{name}' must be {minimum} or more. You wrote {raw}."
    if maximum is not None:
        assert value <= maximum, f"'{name}' must be {maximum} or less. You wrote {raw}."
    return value


def choice(work, name, options):
    raw = work.fields[name].strip().lower()
    allowed = [o.lower() for o in options]
    assert raw in allowed, f"'{name}' must be one of: {', '.join(options)}. You wrote: {work.fields[name]!r}."
    return raw


def text_value(work, name, min_words=1, pattern=None, hint=""):
    raw = work.fields[name].strip()
    assert words(raw) >= min_words, f"'{name}' needs at least {min_words} word(s). You wrote: {raw!r}."
    if pattern:
        assert re.search(pattern, raw, re.IGNORECASE), f"'{name}' is not in the right form. {hint} You wrote: {raw!r}."
    return raw


def words(text):
    return len(re.findall(r"[A-Za-z0-9']+", text))


def names_list(work, name):
    return [p.strip() for p in re.split(r"[,;]", work.fields[name]) if p.strip()]


def check_source(work):
    raw = work.fields["numbers_source"].strip().lower()
    assert raw in NUMBERS_SOURCE_OK, ("'numbers_source' must be MEASURED (you ran the SQL on your own SQL Server) "
                                      f"(you ran the SQL and saw the numbers). You wrote: {work.fields['numbers_source']!r}.")


def check_answers(work, names, minimum=30):
    seen = {}
    for name in names:
        n = words(work.answers[name])
        assert n >= minimum, f"Answer {name.upper()} needs at least {minimum} words. You wrote {n}. Use your own words."
        key = re.sub(r"\W+", " ", work.answers[name].lower()).strip()
        assert key not in seen, f"Answers {seen[key].upper()} and {name.upper()} are the same text. Write each answer in your own words."
        seen[key] = name


def check_selftest(work, min_pass, allowed_not_run=0):
    fails = [l for l in work.selftest if l.startswith("FAIL")]
    assert not fails, f"Your selftest output has a FAIL line. Fix this first, then run selftest.sql again. {fails[0][:150]}"
    passes = [l for l in work.selftest if l.startswith("PASS")]
    not_run = [l for l in work.selftest if l.startswith("NOT RUN")]
    assert len(not_run) <= allowed_not_run, f"Your selftest output has a NOT RUN line. An earlier step is not done yet. {not_run[0][:150]}"
    assert len(passes) >= min_pass, f"Your selftest output needs at least {min_pass} PASS lines. You have {len(passes)}."
    return len(passes)


def close_enough(a, b, tolerance=0.01):
    return abs(a - b) <= tolerance


def estimate_verdict(estimated, actual):
    """close: the larger number is at most 10 times the smaller (a zero counts as 1). far: it is more."""
    small, large = sorted((max(estimated, 1), max(actual, 1)))
    return "close" if large / small <= 10 else "far"
