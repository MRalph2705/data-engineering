"""Check lesson text against the measurable rules of Simplified Technical English (ASD-STE100).

    python tools/ste_lint.py lessons/001-rank-rows/README.md

This is NOT a full ASD-STE100 check. It does not know the approved dictionary. It tests the rules a
program can test: sentence and paragraph length, contractions, words STE does not allow for these
meanings, and some risky grammar. ERROR lines must be fixed. WARN lines need a second look.
Code blocks, tables, headings and inline code are not checked.
"""
import re
import sys
from pathlib import Path

PROCEDURE_MAX = 20     # words in an instruction (numbered step)
SENTENCE_MAX = 25      # words in any other sentence
PARAGRAPH_MAX = 6      # sentences

BANNED = {
    "should": "use 'must' (required) or 'can' (possible)", "may": "use 'can' or 'must'", "might": "use 'can'",
    "could": "use 'can'", "would": "use 'will' or rewrite", "shall": "use 'must'",
    "e.g.": "write 'for example'", "i.e.": "write 'that is' or rewrite", "etc.": "list the items",
    "and/or": "choose 'and' or 'or'", "utilize": "use 'use'", "utilise": "use 'use'",
}
CONTRACTION = re.compile(r"\b\w+(n't|'re|'ve|'ll|'d|'m)\b|\b(it's|that's|let's|there's|what's|here's)\b", re.IGNORECASE)
PASSIVE = re.compile(r"\b(is|are|was|were|been|be)\s+(?!used\b)\w+ed\b", re.IGNORECASE)
PROGRESSIVE = re.compile(r"\b(is|are|was|were)\s+\w+ing\b", re.IGNORECASE)
VAGUE = re.compile(r"\b(very|quite|really|simply|easily|basically|just|obviously|actually)\b", re.IGNORECASE)


def prose_blocks(text):
    """Yield (line_number, kind, text). kind is 'step' for numbered list items, 'text' for the rest."""
    in_code = False
    buf, start = [], 0
    def flush():
        nonlocal buf
        if buf:
            yield (start, "text", " ".join(buf))
        buf = []
    lines = text.splitlines()
    for number, raw in enumerate(lines, 1):
        line = raw.rstrip()
        if line.strip().startswith("```"):
            yield from flush()
            in_code = not in_code
            continue
        if in_code or line.strip().startswith(("|", "#", "<!--", "---", ">")) and not line.strip().startswith("> "):
            yield from flush()
            continue
        if line.strip().startswith("> "):
            line = line.strip()[2:]
        if not line.strip():
            yield from flush()
            continue
        step = re.match(r"^\s*\d+[.)]\s+(.*)", line)
        bullet = re.match(r"^\s*[-*]\s+(.*)", line)
        if step or bullet:
            yield from flush()
            yield (number, "step" if step else "text", (step or bullet).group(1))
            continue
        if re.match(r"^(Part|Where|Time|Needs):", line.strip()):
            continue
        if not buf:
            start = number
        buf.append(line.strip())
    yield from flush()


def clean(text):
    text = re.sub(r"`[^`]*`", "X", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[*_]{1,2}([^*_]+)[*_]{1,2}", r"\1", text)
    return text


def sentences(text):
    text = re.sub(r"\b(e\.g|i\.e|etc|vs)\.", lambda m: m.group(0).replace(".", "#"), text)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(\"'])", text.strip())
    return [p.replace("#", ".").strip() for p in parts if p.strip()]


def lint(path):
    text = Path(path).read_text(encoding="utf-8")
    problems = []
    for line_no, kind, block in prose_blocks(text):
        block = clean(block)
        sents = sentences(block)
        if kind == "text" and len(sents) > PARAGRAPH_MAX:
            problems.append(("ERROR", line_no, f"paragraph has {len(sents)} sentences (maximum {PARAGRAPH_MAX})"))
        for sentence in sents:
            words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-.]*", sentence)
            limit = PROCEDURE_MAX if kind == "step" else SENTENCE_MAX
            if len(words) > limit:
                problems.append(("ERROR", line_no, f"{len(words)} words (maximum {limit}): {sentence[:70]}..."))
            if CONTRACTION.search(sentence):
                problems.append(("ERROR", line_no, f"contraction: {CONTRACTION.search(sentence).group(0)}"))
            low = sentence.lower()
            for word, advice in BANNED.items():
                if re.search(r"(?<![\w])" + re.escape(word) + r"(?![\w])", low):
                    problems.append(("ERROR", line_no, f"word '{word}' is not allowed: {advice}"))
            if ";" in sentence:
                problems.append(("ERROR", line_no, "semicolon: write two sentences"))
            for pattern, label in ((PASSIVE, "passive voice"), (PROGRESSIVE, "progressive tense"), (VAGUE, "vague word")):
                found = pattern.search(sentence)
                if found:
                    problems.append(("WARN", line_no, f"{label}: '{found.group(0)}'"))
    return problems


def main(paths):
    errors = warns = 0
    for p in paths:
        for level, line, message in lint(p):
            print(f"{p}:{line}: {level}: {message}")
            errors += level == "ERROR"
            warns += level == "WARN"
    print(f"{errors} errors, {warns} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
