"""Shared helpers for the Python and DSA lessons (033 to 040). Python 3.9 or newer, standard library only."""
import importlib.util
import re
import sys
from pathlib import Path


class NotWritten(AssertionError):
    """Raised when the student has not written the answer yet."""


def load_work(path):
    """Import the student's work.py from its path. A blank file imports fine: its stubs raise only when called."""
    path = Path(path)
    name = "work_" + path.parent.name.replace("-", "_")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def explain_words(path, marker="# EXPLAIN:"):
    """Count the words the student wrote after the EXPLAIN marker (comment lines only).

    This is the marker logic of tsql_run.explain_words, with a Python comment marker.
    Text in round brackets does not count, so the placeholder in the blank file counts as 0.
    """
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith(marker):
            parts = [line.strip()[len(marker):]]
            for follow in lines[i + 1:]:
                if follow.strip().startswith("#"):
                    parts.append(follow.strip()[1:])
                else:
                    break
            text = re.sub(r"\([^)]*\)", "", " ".join(parts))
            return len(re.findall(r"[A-Za-z0-9']+", text))
    return 0


def shuffled(n, seed=12345):
    """The numbers 0 to n-1 in a fixed pseudo-random order. The same on every computer and every Python version."""
    items = list(range(n))
    x = seed
    for i in range(n - 1, 0, -1):
        x = (x * 1103515245 + 12345) % 2147483648
        j = (x >> 8) % (i + 1)
        items[i], items[j] = items[j], items[i]
    return items


class Tracked:
    """A number that counts every comparison. Used to count work without a clock."""
    compares = 0

    def __init__(self, value):
        self.value = value

    @classmethod
    def reset(cls):
        cls.compares = 0

    def __lt__(self, other):
        Tracked.compares += 1
        return self.value < other.value

    def __le__(self, other):
        Tracked.compares += 1
        return self.value <= other.value

    def __gt__(self, other):
        Tracked.compares += 1
        return self.value > other.value

    def __ge__(self, other):
        Tracked.compares += 1
        return self.value >= other.value

    def __eq__(self, other):
        return self.value == other.value

    def __hash__(self):
        return hash(self.value)

    def __repr__(self):
        return f"Tracked({self.value})"
