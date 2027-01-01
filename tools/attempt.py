"""Tell a blank or unchanged work file from a real attempt.

tools/blank.json holds a fingerprint of every blank work file. Comments and layout do not count,
so a file with only new comments is still unchanged.

    python tools/make_blank.py     write the fingerprints again after a lesson author changes a blank file
"""
import hashlib
import io
import json
import re
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "tools" / "blank.json"


def work_file(folder):
    return next(iter(sorted(Path(folder).glob("work.*"))), None)


def _python_words(text):
    skip = {tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.ENCODING, tokenize.ENDMARKER}
    try:
        return " ".join(t.string for t in tokenize.generate_tokens(io.StringIO(text).readline)
                        if t.type not in skip and t.string.strip())
    except (tokenize.TokenError, SyntaxError):  # broken code is still a change
        return "".join(text.split())


def fingerprint(path):
    text = Path(path).read_text(encoding="utf-8-sig", errors="replace")
    if path.suffix == ".sql":
        text = re.sub(r"('(?:[^']|'')*')|/\*.*?\*/|--[^\n]*", lambda m: m.group(1) or "", text, flags=re.DOTALL)
        text = "".join(text.split()).rstrip(";").lower()
    elif path.suffix == ".py":
        text = _python_words(text)
    else:
        text = "".join(text.split())
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def current_fingerprints():
    out = {}
    for folder in sorted((ROOT / "lessons").iterdir()):
        work = work_file(folder) if folder.is_dir() else None
        if work:
            out[folder.name] = fingerprint(work)
    return out


def blank_fingerprints():
    return json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}


def is_attempt(folder):
    """True when the work file differs from the blank one. With no fingerprint the answer is False."""
    work = work_file(folder)
    blank = blank_fingerprints().get(Path(folder).name)
    return bool(work and blank and fingerprint(work) != blank)
