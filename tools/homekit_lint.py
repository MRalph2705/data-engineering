"""Static checks for the HOME lab lessons. SQL Server is NOT available here, so these checks are weak by design.

    python tools/homekit_lint.py 041 042 043 044 045 046

They catch typing mistakes only: unbalanced quotes, a semicolon before ELSE, unbalanced BEGIN and END,
a selftest.sql that cannot print PASS, FAIL and NOT RUN, and T-SQL that the sqlglot parser cannot read.
They do NOT prove that a statement is valid on SQL Server 2017.
"""
import logging
import re
import sys
from pathlib import Path

import sqlglot
from sqlglot import exp

logging.getLogger("sqlglot").setLevel(logging.CRITICAL)

ROOT = Path(__file__).resolve().parent.parent


def strip_comments(sql):
    sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)
    return re.sub(r"--[^\n]*", "", sql)


def strip_strings(sql):
    """Remove string literals (a doubled quote stays inside the literal)."""
    return re.sub(r"N?'(?:[^']|'')*'", "''", sql)


def sql_blocks(folder):
    """Yield (label, sql) for selftest.sql and for every fenced sql block in README.md and work.md."""
    selftest = folder / "selftest.sql"
    if selftest.exists():
        yield "selftest.sql", selftest.read_text(encoding="utf-8")
    for name in ("README.md", "work.md"):
        path = folder / name
        if path.exists():
            for i, block in enumerate(re.findall(r"```sql\n(.*?)```", path.read_text(encoding="utf-8"), re.DOTALL), 1):
                yield f"{name} sql block {i}", block


def lint_sql(label, sql):
    problems = []
    body = strip_comments(sql)
    if body.count("'") % 2:
        problems.append(f"{label}: odd number of single quotes")
    if re.search(r";\s*ELSE\b", body, re.IGNORECASE):
        problems.append(f"{label}: a semicolon before ELSE is a syntax error")
    body = strip_strings(body) if body.count("'") % 2 == 0 else body
    begins = len(re.findall(r"\bBEGIN\b", body, re.IGNORECASE)) - len(re.findall(r"\bBEGIN\s+TRAN(SACTION)?\b", body, re.IGNORECASE))
    ends = len(re.findall(r"\bEND\b", body, re.IGNORECASE)) - len(re.findall(r"\bCASE\b", body, re.IGNORECASE))
    if begins != ends:
        problems.append(f"{label}: {begins} BEGIN against {ends} END (CASE ... END not counted)")
    if "<" in body and re.search(r"<[A-Za-z_ ]+>", body):
        return problems  # template with placeholders: do not try to parse
    for batch in re.split(r"^\s*GO\s*$", body, flags=re.MULTILINE | re.IGNORECASE):
        if not batch.strip() or re.search(r"\b(IF|BEGIN|RESTORE|EXEC|EXECUTE|DECLARE|PRINT|ALTER\s+DATABASE|PARTITION|COLUMNSTORE|USE)\b", batch, re.IGNORECASE):
            continue  # procedural or server-level T-SQL: sqlglot cannot judge it
        try:
            parsed = sqlglot.parse(batch, read="tsql")
        except Exception as error:  # a warning only
            problems.append(f"WARN {label}: sqlglot cannot read a batch ({' '.join(str(error).split())[:120]})")
            continue
        if any(isinstance(tree, exp.Command) for tree in parsed if tree is not None):
            continue  # sqlglot fell back to a plain command: no judgement possible
    return problems


def lint_lesson(folder):
    problems = []
    selftest = folder / "selftest.sql"
    if not selftest.exists():
        problems.append("selftest.sql is missing")
    else:
        text = selftest.read_text(encoding="utf-8")
        for word in ("PASS", "FAIL", "NOT RUN"):
            if f"'{word}:" not in text:
                problems.append(f"selftest.sql never prints {word}")
        if re.search(r"\b(CREATE|ALTER|DROP|INSERT|UPDATE|DELETE|TRUNCATE)\b", strip_strings(strip_comments(text)), re.IGNORECASE):
            problems.append("selftest.sql must only READ, but it contains a changing statement")
    for label, sql in sql_blocks(folder):
        problems.extend(lint_sql(label, sql))
    return problems


def main(argv):
    folders = sorted(p for p in (ROOT / "lessons").iterdir() if p.is_dir() and (not argv or p.name.split("-")[0] in argv))
    errors = 0
    for folder in folders:
        problems = lint_lesson(folder)
        hard = [p for p in problems if not p.startswith("WARN")]
        errors += len(hard)
        print(("OK    " if not hard else "ERROR ") + folder.name + (f"  ({len(problems) - len(hard)} warnings)" if len(problems) > len(hard) else ""))
        for p in problems:
            print("        - " + p)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
