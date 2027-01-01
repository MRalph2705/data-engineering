"""Shared helpers for the system-design and behavioural lessons (048 to 057).

Used by the check.py files. A student does not need to read this file.
"""
import importlib.util
import re
from pathlib import Path

PLACEHOLDER = "NOT WRITTEN YET"


class NotWritten(AssertionError):
    """The work file still holds the template text."""


def load_work(path):
    """Import a work.py file by path. A blank file imports fine, because its stubs raise only when called."""
    spec = importlib.util.spec_from_file_location("student_work", str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def words(text):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-]*", text)


def strip_html_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)


def md_sections(text):
    """Return a list of (heading, body) for every line that starts with '## '. Text before the first heading is dropped."""
    parts = re.split(r"^##[ \t]+(.+?)[ \t]*$", text, flags=re.MULTILINE)
    return [(parts[i].strip(), parts[i + 1].strip()) for i in range(1, len(parts) - 1, 2)]


def explain_words_py(path, marker="# EXPLAIN:"):
    """Count the words after the marker (comment lines only). Raise NotWritten while the placeholder is there."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith(marker):
            parts = [line.strip()[len(marker):]]
            for follow in lines[i + 1:]:
                if follow.strip().startswith("#"):
                    parts.append(follow.strip()[1:])
                else:
                    break
            text = " ".join(parts)
            if PLACEHOLDER in text:
                raise NotWritten(f"{PLACEHOLDER}: write your own explanation after '{marker}' in work.py.")
            return len(words(text))
    return 0
