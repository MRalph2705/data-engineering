"""Helpers for the Python checks in the Pipelines lessons (042 to 047).

    load_work(path)           import the student's work.py as a module
    explain_words_py(path)    count the words after '# EXPLAIN:' (comment lines only)
"""
import importlib.util
import re
import sys
from pathlib import Path


def load_work(path, name="work"):
    path = Path(path)
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def explain_words_py(path, marker="# EXPLAIN:"):
    """The words the student wrote after the marker. The text in round brackets (the placeholder) does not count."""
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


def load_md(path, name="work_md"):
    """Run every ```python block of a Markdown work file, in order, as one module. Return the module.
    Used by lesson 043, where the work file is work.md. In a Python prompt:
        import sys; sys.path.insert(0, "../../tools")
        from pipekit_check import load_md
        w = load_md("work.md")
    """
    import types
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    blocks = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    tools = str(Path(__file__).resolve().parent)
    if tools not in sys.path:
        sys.path.insert(0, tools)
    exec(compile("\n".join(blocks), str(path), "exec"), module.__dict__)
    return module


def md_table_rows(path, columns=9):
    """The rows of the decision table in a Markdown file: lines that start with '| 1 |' to '| 9 |'.
    Return a dict: row number -> list of cell texts."""
    rows = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\|\s*(\d)\s*\|", line)
        if match:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= columns:
                rows[int(match.group(1))] = cells
    return rows


def explain_words_md(path, marker="EXPLAIN:"):
    """Words after the line that starts with EXPLAIN: to the end of the file. Text in round brackets does not count."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith(marker):
            text = " ".join([line.strip()[len(marker):]] + lines[i + 1:])
            text = re.sub(r"\([^)]*\)", "", text)
            return len(re.findall(r"[A-Za-z0-9']+", text))
    return 0
