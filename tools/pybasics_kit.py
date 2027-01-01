"""Shared helpers for the Python basics lessons (009 to 017). Python 3.9 or newer, standard library only."""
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


def show_call(fn, args, kwargs=None):
    """Write a call the way a student types it, for example line_total(2.5, 4)."""
    parts = [repr(a) for a in args] + [f"{k}={v!r}" for k, v in (kwargs or {}).items()]
    return f"{fn.__name__}({', '.join(parts)})"


def call(fn, *args, **kwargs):
    """Call a student function. Fail with a plain message when it returns None (a missing return)."""
    result = fn(*args, **kwargs)
    if result is None:
        raise AssertionError(f"{show_call(fn, args, kwargs)} returned None. Did you write a return line? "
                             "A function that only prints gives back None.")
    return result


def same(fn, args, want, kwargs=None, hint=""):
    """Call fn(*args) and compare with want. The message shows the call, what you got and what is right."""
    kwargs = kwargs or {}
    got = call(fn, *args, **kwargs)
    assert got == want, (
        f"{show_call(fn, args, kwargs)} must give {want!r} but gives {got!r}. {hint}".strip())
    return got
