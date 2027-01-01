"""Run a T-SQL file on a DuckDB stand-in. This is PRACTICE feedback, not SQL Server.

A lesson is passed only when its selftest.sql has run on SQL Server (python go.py ssms NNN).

The stand-in copies the SQL Server behaviour that matters in these lessons:
text compares without case, int / int gives a whole number, AVG of whole numbers is a whole number,
LEN ignores trailing spaces, + joins text. tools/tsql_dialect.py rejects common non-T-SQL.
Temporary tables (#Name) become plain temporary tables called Name.
"""
import re
from pathlib import Path

import duckdb
import sqlglot
from sqlglot import exp
from sqlglot.tokens import TokenType
from sqlglot.dialects.tsql import TSQL

import tsql_dialect

SKIP = re.compile(r"^\s*(SET\s+(STATISTICS|NOCOUNT|SHOWPLAN|XACT_ABORT|ANSI_NULLS|QUOTED_IDENTIFIER)\b|PRINT\b|USE\b)", re.IGNORECASE)
NEW_STATEMENT = re.compile(r"^\s*(DELETE|INSERT|DROP|UPDATE|WITH|TRUNCATE|CREATE|SELECT)\b", re.IGNORECASE)
OLD_DROP = re.compile(r"\bIF\s+OBJECT_ID\s*\(\s*N?'tempdb\.\.(#\w+)'\s*(?:,\s*N?'U'\s*)?\)\s+IS\s+NOT\s+NULL\s+"
                      r"(?:BEGIN\s+)?DROP\s+TABLE\s+\1\s*;?(?:\s*END\b\s*;?)?", re.IGNORECASE)
TEXT_NODES = (exp.DPipe, exp.Concat, exp.ConcatWs, exp.Upper, exp.Lower, exp.Substring, exp.Trim, exp.Left, exp.Right)


class NotWritten(AssertionError):
    pass


def strip_comments(text):
    """Remove comments. Quoted text that holds -- or /* stays."""
    pattern = r"('(?:[^']|'')*')|/\*.*?\*/|--[^\n]*"
    return re.sub(pattern, lambda m: m.group(1) or "", text, flags=re.DOTALL)


def code_after_setup(text):
    """The student's own code: everything after SETUP-END, without comments."""
    match = re.search(r"--[ \t]*SETUP-END[^\n]*\n", text)
    return strip_comments(text[match.end():] if match else text).strip()


def is_written(path):
    return bool(code_after_setup(Path(path).read_text(encoding="utf-8")))


def _hint(batch):
    lines = [ln.strip() for ln in batch.splitlines() if ln.strip()]
    for before, line in zip(lines, lines[1:]):
        if NEW_STATEMENT.match(line) and not before.endswith((";", ",", "(", "AS", "as", "UNION ALL", "UNION")):
            return f"Likely cause: a statement has no ; at the end:\n    {before[-60:]}\n    {line[:60]}\n"
    return ""


def split_batches(text):
    return [b for b in re.split(r"^\s*GO\s*;?\s*$", text, flags=re.MULTILINE | re.IGNORECASE) if b.strip()]


def connect():
    con = duckdb.connect()
    prepare(con)
    return con


def prepare(con):
    """Settings that make DuckDB answer like a default SQL Server database."""
    con.execute("SET default_collation='nocase'")
    con.execute("SET integer_division=true")


def _is_text(node, text_columns):
    if isinstance(node, exp.Literal):
        return node.is_string
    if isinstance(node, exp.Paren):
        return _is_text(node.this, text_columns)
    if isinstance(node, exp.Column):
        return node.name.lower() in text_columns
    if isinstance(node, exp.Cast):
        return node.to.is_type(*exp.DataType.TEXT_TYPES)
    if isinstance(node, (exp.Add, exp.DPipe)):
        return _is_text(node.this, text_columns) or _is_text(node.expression, text_columns)
    return isinstance(node, TEXT_NODES)


def _plus_to_pipes(node, con):
    """SQL Server joins text with +. Change + to || when one side is clearly text."""
    if not node.find(exp.Add):
        return node
    try:
        text_columns = {r[0].lower() for r in con.execute(
            "SELECT column_name FROM information_schema.columns WHERE data_type = 'VARCHAR'").fetchall()}
    except Exception:
        text_columns = set()
    for add in reversed(list(node.find_all(exp.Add))):  # the inner + first
        if _is_text(add.this, text_columns) or _is_text(add.expression, text_columns):
            new = exp.Paren(this=exp.DPipe(this=add.this, expression=add.expression))
            if add is node:
                node = new
            else:
                add.replace(new)
    return node


def _compact_dates(node, con):
    """SQL Server reads '20250131' as a date. Write it as '2025-01-31' where a date is expected."""
    found = [lit for lit in node.find_all(exp.Literal) if lit.is_string and re.fullmatch(r"(19|20)\d{6}", lit.this)]
    if not found:
        return node
    date_columns = {r[0].lower() for r in con.execute(
        "SELECT column_name FROM information_schema.columns WHERE data_type = 'DATE' OR data_type LIKE 'TIMESTAMP%'").fetchall()}
    for lit in found:
        parent = lit.parent
        as_date = (isinstance(parent, exp.Cast) and parent.to.is_type(*exp.DataType.TEMPORAL_TYPES)) or any(
            word in type(parent).__name__ for word in ("Date", "TsOrDs", "TimeStr"))
        compared = isinstance(parent, (exp.EQ, exp.NEQ, exp.GT, exp.GTE, exp.LT, exp.LTE, exp.Between)) and any(
            isinstance(side, exp.Column) and side.name.lower() in date_columns for side in (parent.this, parent.args.get("expression")))
        if as_date or compared:
            lit.set("this", f"{lit.this[:4]}-{lit.this[4:6]}-{lit.this[6:]}")
    return node


def _temp_names(con):
    return {r[0].lower() for r in con.execute("SELECT table_name FROM duckdb_tables() WHERE temporary").fetchall()}


def _set_variable(con, name, value, label):
    sql = "NULL" if value is None else tsql_dialect.rewrite(_plus_to_pipes(value.copy(), con)).sql(dialect="duckdb")
    _run(con, f'SET VARIABLE "{name.lower()}" = ({sql})', label)


def _run(con, sql, label):
    try:
        return con.execute(sql)
    except Exception as error:
        raise AssertionError(f"{label} failed when it ran: {tsql_dialect.clean_message(error)[:400]}\n"
                             f"The statement began: {sql[:120]!r}")


def execute(con, text, label, lint=True, on_node=None):
    """Run a piece of T-SQL. Return a list of the results of the row-returning statements.

    on_node(node) can take a statement over (return True), for example CREATE INDEX.
    """
    prepare(con)
    results = []
    for batch in split_batches(text):
        batch = OLD_DROP.sub(r"DROP TABLE IF EXISTS \1;", strip_comments(batch))
        if not batch.strip():
            continue
        try:
            if lint:
                tsql_dialect.lint_tokens(batch)
            nodes = sqlglot.parse(batch, read="tsql")
        except tsql_dialect.Rejected as error:
            raise AssertionError(f"{label}: {error}")
        except Exception as error:
            raise AssertionError(f"{label}: The checker could not read a statement: "
                                 f"{tsql_dialect.clean_message(error)[:300]}\n{_hint(batch)}")
        for node in nodes:
            if node is None:
                continue
            start = node.sql(dialect="tsql")
            if SKIP.match(start):
                continue
            if isinstance(node, exp.Declare):
                for item in node.expressions:
                    names = item.this if isinstance(item.this, list) else [item.this]
                    if isinstance(item.args.get("kind"), exp.Schema):
                        raise AssertionError(f"{label}: this checker cannot run a table variable. Use a #temp table.")
                    for name in names:
                        default = item.args.get("default")
                        _set_variable(con, name.name, default if isinstance(default, exp.Expression) else None, label)
                continue
            if isinstance(node, exp.Set):
                for item in node.expressions:
                    pair = item.this
                    if isinstance(pair, exp.EQ) and isinstance(pair.this, exp.Parameter):
                        _set_variable(con, pair.this.name, pair.expression, label)
                continue
            if isinstance(node, exp.Transaction):
                _run(con, "BEGIN TRANSACTION", label)
                continue
            if isinstance(node, (exp.Commit, exp.Rollback)):
                _run(con, "COMMIT" if isinstance(node, exp.Commit) else "ROLLBACK", label)
                continue
            if isinstance(node, tuple(getattr(exp, n) for n in ("Command", "IfBlock", "WhileBlock") if hasattr(exp, n))):
                raise AssertionError(f"{label}: this checker cannot run: {start[:80]!r}. "
                                     "Keep to SELECT, INSERT, UPDATE, DELETE and temporary tables here.")
            if on_node and on_node(node):
                continue
            if lint:
                try:
                    tsql_dialect.lint_tree(node, con, _temp_names(con))
                except tsql_dialect.Rejected as error:
                    raise AssertionError(f"{label}: {error}")
            assign = None
            if isinstance(node, exp.Select) and node.expressions and isinstance(node.expressions[0], exp.EQ) \
                    and isinstance(node.expressions[0].this, exp.Parameter):
                if len(node.expressions) > 1:
                    raise AssertionError(f"{label}: this checker can set one variable in one SELECT.")
                assign = node.expressions[0].this.name
                node = node.copy()
                node.set("expressions", [node.expressions[0].expression])
            sql = tsql_dialect.rewrite(_compact_dates(_plus_to_pipes(node.copy(), con), con)).sql(dialect="duckdb")
            if not sql.strip() or SKIP.match(sql):
                continue
            if assign:
                _run(con, f'SET VARIABLE "{assign.lower()}" = ({sql})', label)
                continue
            cursor = _run(con, sql, label)
            if isinstance(node, (exp.Select, exp.SetOperation)) and not node.args.get("into") and cursor.description:
                results.append(cursor.fetchdf())
    return results


def run_file(path, con, on_node=None):
    """Run a work file: the SETUP block first without the dialect rules, then the rest with them."""
    text = path.read_text(encoding="utf-8")
    match = re.search(r"--[ \t]*SETUP-END[^\n]*\n", text)
    results = []
    if match:
        results += execute(con, text[:match.end()], f"The SETUP block in {path.name}", lint=False, on_node=on_node)
        text = text[match.end():]
    return results + execute(con, text, path.name, on_node=on_node)


def run(path, con=None):
    """Run the whole file. Return (con, results): results is the list of row-returning statements, in order."""
    path = Path(path)
    if not is_written(path):
        raise NotWritten(f"NOT WRITTEN YET: write your code under the SETUP block in {path.name}.")
    con = con or connect()
    return con, run_file(path, con)


def last_result(path):
    con, results = run(path)
    if not results:
        raise AssertionError(f"{Path(path).name} has no final SELECT. The last statement must be a SELECT.")
    frame = results[-1]
    frame.columns = [c.lower() for c in frame.columns]
    return frame


def table(con, name):
    frame = con.execute(f"SELECT * FROM {name}").fetchdf()
    frame.columns = [c.lower() for c in frame.columns]
    return frame


def explain_words(path, marker="-- EXPLAIN:"):
    """Count the words the student wrote after the EXPLAIN marker (comment lines only). The placeholder in brackets does not count."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith(marker):
            parts = [line.strip()[len(marker):]]
            for follow in lines[i + 1:]:
                if follow.strip().startswith("--"):
                    parts.append(follow.strip()[2:])
                else:
                    break
            text = re.sub(r"\([^)]*\)", "", " ".join(parts))
            return len(re.findall(r"[A-Za-z0-9']+", text))
    return 0
