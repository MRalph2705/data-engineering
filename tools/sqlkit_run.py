"""Helpers for lessons 023 to 026 (and 019 to 022). Built on tools/tsql_run.py. It does not change that file.

What it adds:
  run(path, con)        like tsql_run.run, but CREATE INDEX and DROP INDEX are NOT sent to DuckDB.
                        It also returns `log`: the temporary tables and indexes in the order they were made.
                        DuckDB has no CLUSTERED, NONCLUSTERED or INCLUDE. The statements are parsed with sqlglot
                        (so a syntax error still fails) and recorded in the list `indexes`.
  measured(path)        read the numbers a student pastes after the line "-- MEASURED" (.sql) or "# MEASURED" (.py).
  explain_words_py()    count the words after "# EXPLAIN:" in a .py file.
  py_is_written(path)   True when a work.py has code after the line "# YOUR CODE STARTS HERE".
  load_py(path)         import a work.py by path.
  where_columns_bare()  helper for lesson 026: is a column wrapped in a function inside a WHERE clause?

This is a test of LOGIC. DuckDB does not give SQL Server plans or reads.
"""
import importlib.util
import re
from pathlib import Path
from types import SimpleNamespace

import sqlglot
from sqlglot import exp

import tsql_run
from tsql_run import NotWritten, explain_words, table  # noqa: F401  (re-exported for the checks)


def _index_info(node):
    index = node.this
    params = index.args.get("params")
    keys = []
    for col in params.args.get("columns") or []:
        keys.append({"name": col.this.name.lower(), "desc": bool(col.args.get("desc"))})
    include = [c.name.lower() for c in (params.args.get("include") or [])]
    kind = str(node.args.get("kind") or "").upper()
    return {"name": index.name, "table": index.args["table"].name.lower(),
            "clustered": "NONCLUSTERED" not in kind and "CLUSTERED" in kind,
            "unique": bool(node.args.get("unique")), "keys": [k["name"] for k in keys],
            "desc": [k["desc"] for k in keys], "include": include, "sql": node.sql(dialect="tsql")}


def run(path, con=None):
    """Run the whole file in DuckDB. Return a namespace with con, results (row-returning statements) and indexes."""
    path = Path(path)
    if not tsql_run.is_written(path):
        raise NotWritten(f"NOT WRITTEN YET: write your code under the SETUP block in {path.name}.")
    con = con or tsql_run.connect()
    indexes, log = [], []

    def on_node(node):
        if isinstance(node, exp.Create) and isinstance(node.this, exp.Index):
            indexes.append(_index_info(node))
            log.append(("index", indexes[-1]["name"].lower()))
            return True
        if isinstance(node, exp.Drop) and str(node.args.get("kind")).upper() == "INDEX":
            name = node.this.name if node.this is not None else ""
            indexes[:] = [i for i in indexes if i["name"].lower() != name.lower()]
            return True
        into = node.args.get("into") if isinstance(node, exp.Select) else None
        target = into.this if into else node.this if isinstance(node, exp.Create) else None
        if target is not None and not isinstance(target, str):
            table_node = target.this if isinstance(target, exp.Schema) else target
            log.append(("table", table_node.name.lower()))
        return False

    results = tsql_run.run_file(path, con, on_node=on_node)
    return SimpleNamespace(con=con, results=results, indexes=indexes, log=log)


def measured(path):
    """Numbers after '-- MEASURED' (in a .sql file) or '# MEASURED' (in a .py file). Lines look like '-- name = 123'.

    A blank or a non-number value gives None. A comma in a number is allowed (1,234).
    """
    out, inside = {}, False
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if re.match(r"(--|#)\s*MEASURED", text, re.IGNORECASE):
            inside = True
            continue
        if inside:
            if not text.startswith(("--", "#")):
                break
            m = re.match(r"(?:--|#)\s*([a-z_0-9]+)\s*=\s*(\S*)", text)
            if m:
                value = m.group(2).replace(",", "")
                out[m.group(1)] = int(value) if re.fullmatch(r"\d+", value) else None
    return out


def explain_words_py(path, marker="# EXPLAIN:"):
    """Count the words after the EXPLAIN marker in a .py file (comment lines only). Text in brackets does not count."""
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


def py_is_written(path):
    text = Path(path).read_text(encoding="utf-8")
    match = re.search(r"#\s*YOUR CODE STARTS HERE[^\n]*\n", text)
    body = text[match.end():] if match else text
    body = "\n".join(l for l in body.splitlines() if not l.strip().startswith("#"))
    return bool(body.strip())


def load_py(path):
    path = Path(path)
    if not py_is_written(path):
        raise NotWritten(f"NOT WRITTEN YET: write your code under the line '# YOUR CODE STARTS HERE' in {path.name}.")
    spec = importlib.util.spec_from_file_location("student_work", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


COMPARE = (exp.EQ, exp.NEQ, exp.GT, exp.GTE, exp.LT, exp.LTE, exp.Like, exp.ILike)


def wrapped_columns(sql):
    """Return the list of WHERE comparisons in which a column sits inside a function, a cast or arithmetic.

    Such a predicate is not sargable: SQL Server cannot seek on the column. A plain column on one side is fine.
    The other side can be a constant expression such as DATEADD(YEAR, 1, '2025-01-01').
    """
    bad = []
    for tree in sqlglot.parse(sql, read="tsql"):
        for where in tree.find_all(exp.Where):
            for node in where.find_all(*COMPARE, exp.Between):
                sides = [node.this] + ([node.args["low"], node.args["high"]] if isinstance(node, exp.Between)
                                       else [node.args.get("expression")])
                for side in sides:
                    while isinstance(side, exp.Paren):
                        side = side.this
                    if side is not None and not isinstance(side, exp.Column) and side.find(exp.Column):
                        bad.append(node.sql(dialect="tsql"))
    return bad
