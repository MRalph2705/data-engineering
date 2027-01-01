"""Make the DuckDB practice checker behave more like SQL Server 2017.

Two jobs:
  lint_tokens(text) and lint_tree(node, con)  reject SQL that SQL Server rejects but DuckDB accepts.
  rewrite(node, con)                          fix places where the two give a different answer.

This is a list of KNOWN differences. It is not complete. Only SQL Server can decide (run selftest.sql).
"""
import re

from sqlglot import exp
from sqlglot.tokens import TokenType
from sqlglot.dialects.tsql import TSQL

# name -> what to write in T-SQL
NOT_TSQL_FUNCTIONS = {
    "LENGTH": "LEN", "SUBSTR": "SUBSTRING", "STRPOS": "CHARINDEX", "INSTR": "CHARINDEX", "NVL": "ISNULL or COALESCE",
    "IFNULL": "ISNULL or COALESCE", "STRFTIME": "FORMAT or CONVERT", "DATE_TRUNC": "DATEFROMPARTS", "DATETRUNC": "DATEFROMPARTS",
    "EXTRACT": "DATEPART, YEAR or MONTH", "DATE_PART": "DATEPART", "TO_CHAR": "FORMAT or CONVERT", "TO_DATE": "CAST or CONVERT",
    "NOW": "GETDATE()", "TODAY": "CAST(GETDATE() AS DATE)", "DATE_DIFF": "DATEDIFF", "DATE_ADD": "DATEADD",
    "GREATEST": "CASE (GREATEST is newer than 2017)", "LEAST": "CASE (LEAST is newer than 2017)",
    "GENERATE_SERIES": "a numbers query (newer than 2017)", "DATE_BUCKET": "DATEADD (newer than 2017)",
    "GROUP_CONCAT": "STRING_AGG", "LISTAGG": "STRING_AGG", "ARRAY_AGG": "STRING_AGG", "MEDIAN": "PERCENTILE_CONT",
    "COUNT_IF": "SUM(CASE ...)", "LPAD": "RIGHT or REPLICATE", "RPAD": "LEFT or REPLICATE", "REGEXP_MATCHES": "LIKE",
    "REGEXP_REPLACE": "REPLACE", "SPLIT_PART": "SUBSTRING and CHARINDEX", "STARTS_WITH": "LIKE", "CONTAINS": "LIKE",
}
NOT_TSQL_WORDS = {
    "LIMIT": "SQL Server has no LIMIT. Write SELECT TOP (n).",
    "QUALIFY": "SQL Server has no QUALIFY. Filter the row number in a CTE.",
    "ILIKE": "SQL Server has no ILIKE. Write LIKE.",
    "INTERVAL": "SQL Server has no INTERVAL. Write DATEADD.",
    "NATURAL": "SQL Server has no NATURAL JOIN. Write JOIN ... ON.",
    "TRUE": "SQL Server has no TRUE value. Use 1.",
    "FALSE": "SQL Server has no FALSE value. Use 0.",
    "EXCLUDE": "SQL Server has no EXCLUDE. List the columns.",
}


class Rejected(AssertionError):
    pass


def _reject(message, line=None):
    where = f" (line {line} of this part)" if line else ""
    raise Rejected(f"SQL Server does not accept this{where}: {message}")


def lint_tokens(text):
    """Check the words and symbols. Comments and quoted text are not looked at."""
    tokens = TSQL().tokenize(text)
    for i, tok in enumerate(tokens):
        raw = text[tok.start:tok.end + 1]
        word = raw.upper()
        before = tokens[i - 1] if i else None
        after = tokens[i + 1] if i + 1 < len(tokens) else None
        after_word = text[after.start:after.end + 1].upper() if after else ""
        before_word = text[before.start:before.end + 1].upper() if before else ""
        if raw == "==":
            _reject("write = and not ==.", tok.line)
        if raw == "||":
            _reject("join text with + or CONCAT, not ||.", tok.line)
        if raw == "::":
            _reject("write CAST(value AS type), not ::.", tok.line)
        if raw.startswith('"') and before_word != "AS":
            _reject(f"{raw} in double quotes is a column name, not text. Use single quotes for text.", tok.line)
        if tok.token_type in (TokenType.STRING, TokenType.NATIONAL_STRING) or raw.startswith(('[', '"', "'")):
            continue
        if before_word in (".", "AS", "@", "#"):
            continue
        if word in NOT_TSQL_WORDS:
            _reject(NOT_TSQL_WORDS[word], tok.line)
        if word in NOT_TSQL_FUNCTIONS and after_word == "(":
            _reject(f"there is no {word} function here. Use {NOT_TSQL_FUNCTIONS[word]}.", tok.line)
        if raw == "," and (after_word in ("FROM", "WHERE", "GROUP", "ORDER", "HAVING", "INTO", ")", ";") or not after):
            _reject("there is a comma too many. Delete the comma after the last item.", tok.line)
        if word == "USING" and after_word == "(":
            _reject("JOIN ... USING does not exist. Write JOIN ... ON.", tok.line)
        if word == "ALL" and before_word.split()[-1:] == ["BY"]:
            _reject("GROUP BY ALL does not work like this. List the columns.", tok.line)
        if word == "NULLS" and after_word in ("FIRST", "LAST"):
            _reject("there is no NULLS FIRST or NULLS LAST. Sort by a CASE expression.", tok.line)
        if word in ("TEMP", "TEMPORARY") and before_word == "CREATE":
            _reject("write CREATE TABLE #Name.", tok.line)
        if word == "REPLACE" and before_word == "OR" and i > 1 and text[tokens[i - 2].start:tokens[i - 2].end + 1].upper() == "CREATE":
            _reject("CREATE OR REPLACE does not exist. Use DROP TABLE IF EXISTS first.", tok.line)
        if word == "OFFSET" and i + 2 < len(tokens):
            rows = text[tokens[i + 2].start:tokens[i + 2].end + 1].upper()
            if after.token_type == TokenType.NUMBER and rows not in ("ROW", "ROWS"):
                _reject("write ORDER BY ... OFFSET n ROWS FETCH NEXT m ROWS ONLY.", tok.line)


def _columns_of(source, con, ctes, seen=()):
    """The column names a FROM source gives. None when they are not known."""
    if isinstance(source, exp.Subquery):
        return _projected(source.this, con, ctes, seen)
    if isinstance(source, exp.Table):
        name = source.name.lower()
        if name in ctes and name not in seen:
            cte = ctes[name]
            alias = cte.args.get("alias")
            if alias is not None and alias.columns:
                return {c.name.lower() for c in alias.columns}
            return _projected(cte.this, con, ctes, seen + (name,))
        try:
            return {row[0].lower() for row in con.execute(f'DESCRIBE "{source.name}"').fetchall()}
        except Exception:
            return None
    return None


def _sources(select):
    out = []
    start = select.args.get("from_") or select.args.get("from")
    if start is not None:
        out.append(start.this)
    out.extend(j.this for j in select.args.get("joins") or [])
    return out


def _projected(query, con, ctes, seen=()):
    if isinstance(query, exp.SetOperation):
        return _projected(query.left, con, ctes, seen)
    if not isinstance(query, exp.Select):
        return None
    names = set()
    for item in query.expressions:
        if isinstance(item, exp.Star) or (isinstance(item, exp.Column) and isinstance(item.this, exp.Star)):
            for source in _sources(query):
                cols = _columns_of(source, con, ctes, seen)
                if cols is None:
                    return None
                names |= cols
        elif item.output_name:
            names.add(item.output_name.lower())
    return names


def _own_columns(node):
    """Columns without a table name in this part, not counting nested queries."""
    stack = [node]
    while stack:
        item = stack.pop()
        if isinstance(item, exp.Query) and item is not node:
            continue
        if isinstance(item, exp.Column) and not item.table:
            yield item
        stack.extend(item.iter_expressions())


def _check_alias_use(select, con, ctes):
    """SQL Server cannot use a column alias in WHERE, GROUP BY, HAVING, ON or the same SELECT list."""
    aliases = {p.alias.lower() for p in select.expressions if isinstance(p, exp.Alias) and p.alias}
    if not aliases:
        return
    known = set()
    node = select
    while node is not None:  # the columns of this query and of the queries around it
        if isinstance(node, exp.Select):
            for source in _sources(node):
                cols = _columns_of(source, con, ctes)
                if cols is None:
                    return  # unknown source: do not guess
                known |= cols
        node = node.parent
    only_alias = aliases - known
    parts = [("WHERE", select.args.get("where")), ("GROUP BY", select.args.get("group")),
             ("HAVING", select.args.get("having"))]
    parts += [("ON", j.args.get("on")) for j in select.args.get("joins") or []]
    parts += [("the same SELECT list", p) for p in select.expressions]
    order = select.args.get("order")
    parts += [("an ORDER BY expression", o.this) for o in (order.expressions if order else []) if not isinstance(o.this, exp.Column)]
    for label, part in parts:
        if part is None:
            continue
        for column in _own_columns(part):
            if column.name.lower() in only_alias:
                _reject(f"the name {column.name} is a column alias. You cannot use it in {label}. Write the expression again.")


def lint_tree(node, con, temp_names):
    """Check one parsed statement."""
    ctes = {c.alias.lower(): c for c in node.find_all(exp.CTE)}
    aliases = {a.name.lower() for a in node.find_all(exp.TableAlias) if a.name}
    for table in node.find_all(exp.Table):
        ident = table.this
        if not isinstance(ident, exp.Identifier) or ident.args.get("temporary") or ident.args.get("global_") or table.db:
            continue
        name = table.name.lower()
        if name in ctes or (name in aliases and isinstance(node, (exp.Update, exp.Delete))):
            continue
        if name in temp_names:
            _reject(f"there is no table {table.name}. The temporary table is #{table.name}.")
        _reject(f"{table.name} is not a temporary table. In this lesson every table name starts with #.")
    for group in node.find_all(exp.Group):
        if any(isinstance(e, exp.Literal) for e in group.expressions):
            _reject("GROUP BY 1 does not work. Write the column name.")
    for select in node.find_all(exp.Select):
        _check_alias_use(select, con, ctes)
        for item in select.expressions:
            inner = item.unalias()
            if isinstance(inner, exp.Predicate) and not isinstance(inner.args.get("this"), exp.Parameter):
                _reject("a comparison cannot be a column. Use CASE WHEN ... THEN 1 ELSE 0 END.")
        parent = select.parent
        derived = isinstance(parent, exp.Subquery) and isinstance(parent.parent, (exp.From, exp.Join))
        inside = derived or isinstance(parent, exp.CTE)
        if derived and not parent.alias:
            _reject("a query in FROM needs a name: (SELECT ...) AS x.")
        named_by_cte = isinstance(parent, exp.CTE) and parent.args.get("alias") is not None and parent.args["alias"].columns
        if (select.args.get("into") or (inside and not named_by_cte)) and any(
                not item.output_name and not isinstance(item, exp.Star) for item in select.expressions):
            _reject("every column needs a name here. Add AS name to each calculation.")
        if inside and select.args.get("order") and not (select.args.get("limit") or select.args.get("offset")):
            _reject("ORDER BY is not allowed in a CTE or a subquery without TOP or OFFSET.")


INT_SUM = "HUGEINT"  # DuckDB gives this type for a SUM of whole numbers


def _truncate_int_average(node):
    """SQL Server: AVG of whole numbers is a whole number."""
    target = node.this if isinstance(node, exp.Window) else node
    if not isinstance(target, exp.Avg) or (isinstance(node, exp.Avg) and isinstance(node.parent, exp.Window)):
        return node
    if isinstance(target.this, exp.Distinct):
        return node
    total = exp.Sum(this=target.this.copy())
    if isinstance(node, exp.Window):
        over = node.copy()
        over.set("this", total)
        total = over
    is_int = exp.EQ(this=exp.func("typeof", total), expression=exp.Literal.string(INT_SUM))
    whole = exp.Anonymous(this="trunc", expressions=[node.copy()])
    return exp.Case(ifs=[exp.If(this=is_int, true=whole)], default=node.copy())


def rewrite(node):
    """Return a copy of the statement that DuckDB answers the way SQL Server does."""
    # CROSS APPLY and OUTER APPLY: write them the way DuckDB reads them.
    for join in node.find_all(exp.Join):
        lateral = join.this
        if isinstance(lateral, exp.Lateral) and lateral.args.get("cross_apply") is not None and not join.args.get("on"):
            cross = lateral.args["cross_apply"]
            lateral.set("cross_apply", None)
            if cross:
                join.set("kind", "CROSS")
            else:
                join.set("side", "LEFT")
                join.set("on", exp.true())
    # LEN ignores trailing spaces.
    for length in list(node.find_all(exp.Length)):
        length.replace(exp.Anonymous(this="length", expressions=[exp.Anonymous(this="rtrim", expressions=[length.this])]))
    for param in list(node.find_all(exp.Parameter)):
        param.replace(exp.Anonymous(this="getvariable", expressions=[exp.Literal.string(param.name.lower())]))
    targets = [n for n in node.find_all(exp.Window, exp.Avg)
               if isinstance(n, exp.Window) and isinstance(n.this, exp.Avg)
               or isinstance(n, exp.Avg) and not isinstance(n.parent, exp.Window)]
    for target in reversed(targets):
        new = _truncate_int_average(target)
        if new is not target:
            if target is node:
                node = new
            else:
                target.replace(new)
    return node


def clean_message(text):
    """Remove colour codes from a parser message."""
    return " ".join(re.sub(r"\x1b\[[0-9;]*m", "", str(text)).split())
