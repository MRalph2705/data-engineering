"""Run every snippet in docs/reference/ and write docs/reference.js.

    python docs/build_reference.py          run all snippets, write reference.js
    python docs/build_reference.py --check  run all snippets, fail if reference.js would change

Each snippet runs alone, in a new process and an empty folder, after its page setup.
Needs: pandas numpy openpyxl pyarrow sqlalchemy pyodbc requests python-dotenv pytest duckdb polars
matplotlib pandera ruff sqlglot "dbt-core>=1.12,<2" "dbt-duckdb<2" pyspark==3.5.1 (and Java), git, bash, PyYAML.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

DOCS = Path(__file__).resolve().parent
SRC = DOCS / "reference"
OUT = DOCS / "reference.js"
FENCE = re.compile(r"^```(.*)$")


def parse(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    page = {"id": path.stem, "title": lines[0].lstrip("# ").strip(), "lessons": "", "intro": [],
            "setup": "", "entries": []}
    entry = None
    i = 1
    while i < len(lines):
        line = lines[i]
        fence = FENCE.match(line)
        if fence:
            info, body = fence.group(1).strip(), []
            i += 1
            while lines[i] != "```":
                body.append(lines[i])
                i += 1
            code = "\n".join(body)
            words = info.split()
            if "setup" in words:
                if "base" in words:
                    base = (SRC / "_base.py").read_text(encoding="utf-8").rstrip()
                    code = (base + "\n" + code).rstrip()
                page["setup"], page["setup_lang"] = code, words[0]
            else:
                if entry is None:
                    raise SystemExit(f"{path.name}: code block before the first ### heading")
                entry["blocks"].append({"info": info, "lang": words[0], "code": code})
        elif line.startswith("### "):
            entry = {"title": line[4:].strip(), "text": [], "blocks": []}
            page["entries"].append(entry)
        elif line.startswith("lessons:") and entry is None:
            page["lessons"] = line.split(":", 1)[1].strip()
        elif line.strip():
            (entry["text"] if entry else page["intro"]).append(line.strip())
        i += 1
    return page


def run_process(cmd, folder, env=None):
    done = subprocess.run(cmd, cwd=folder, capture_output=True, text=True, timeout=300,
                          env={**os.environ, **(env or {})})
    if done.returncode != 0:
        raise RuntimeError((done.stdout + done.stderr)[-3000:])
    return done.stdout.rstrip()


def duck_run(setup, query):
    import duckdb
    import sqlglot
    con = duckdb.connect()
    out = None
    for statement in sqlglot.parse(setup + "\n;\n" + query, read="tsql"):
        if statement is None:
            continue
        sql = statement.sql(dialect="duckdb")
        result = con.execute(sql)
        if statement.key in ("select", "union"):
            out = result.fetchdf().to_string(index=False)
    return out


def dbt_run(pages_entries, commands, folder):
    project = Path(folder)
    (project / "models").mkdir()
    (project / "dbt_project.yml").write_text("name: shop\nprofile: shop\nversion: '1.0'\n", encoding="utf-8")
    (project / "profiles.yml").write_text(
        "shop:\n  target: dev\n  outputs:\n    dev: {type: duckdb, path: shop.duckdb}\n", encoding="utf-8")
    for entry in pages_entries:
        for block in entry["blocks"]:
            if "dbt:" in block["info"]:
                (project / block["info"].split("dbt:")[1].strip()).write_text(block["code"] + "\n", encoding="utf-8")
    env = {"DBT_PROFILES_DIR": str(project), "DBT_SEND_ANONYMOUS_USAGE_STATS": "false"}
    summary = []
    for command in commands.splitlines() + ["dbt build"]:
        parts = command.split()
        parts[0] = str(Path(sys.executable).parent / parts[0])
        out = run_process(parts, project, env)
        done = [l for l in out.splitlines() if "Done. PASS=" in l or "Catalog written" in l or "Completed successfully" in l]
        summary.append(f"{command}: {re.sub(r'^.*?(Done|Catalog|Completed)', r'\1', done[-1]) if done else 'ran'}")
    text = "\n".join(summary[:-1]) + "\nsecond build (incremental): " + summary[-1].split(": ", 1)[1]
    return re.sub(r"\S*/target/catalog\.json", "target/catalog.json", text)


def check_block(page, block):
    """Return (status, output). status says exactly how the snippet was checked."""
    lang, info, code = block["lang"], block["info"], block["code"]
    if "norun:" in info:
        if lang == "python":
            compile(page["setup"] + "\n" + code, page["id"], "exec")
        return "Not run: " + info.split("norun:")[1].strip(), ""
    with tempfile.TemporaryDirectory() as folder:
        if "dbt:" in info:
            return "Run as part of the dbt project below (DuckDB)", ""
        if "dbtrun" in info:
            return "Run with dbt on DuckDB", dbt_run(page["entries"], code, folder)
        if lang == "python":
            script = Path(folder) / "snippet.py"
            script.write_text(page["setup"] + "\nprint('<<<START>>>', flush=True)\n" + code + "\n", encoding="utf-8")
            out = run_process([sys.executable, "-I", str(script)], folder, {"COLUMNS": "100"})
            out = out.split("<<<START>>>", 1)[1].strip("\n")
            if "volatile" in info:
                return "Run. Output changes each time", ""
            return "Run", out
        if lang == "bash":
            bin_dir = str(Path(sys.executable).parent)
            return "Run", run_process(["bash", "-euc", code], folder,
                                      {"PATH": bin_dir + os.pathsep + os.environ["PATH"]})
        if lang == "tsql":
            return "Checked on DuckDB only, not on SQL Server", duck_run(page["setup"], code)
        if lang == "yaml":
            import yaml
            yaml.safe_load(code)
            return "YAML parsed. Not run on GitHub", ""
        return "", ""


def build():
    pages, failures, counts = [], [], {}
    for path in sorted(SRC.glob("*.md")):
        page = parse(path)
        for entry in page["entries"]:
            for block in entry["blocks"]:
                try:
                    block["status"], block["output"] = check_block(page, block)
                except Exception as error:
                    failures.append(f"{path.name} / {entry['title']}: {error}")
                    block["status"], block["output"] = "FAILED", ""
                key = block["status"].split(":")[0] or "Text only"
                counts[key] = counts.get(key, 0) + 1
        for entry in page["entries"]:
            for block in entry["blocks"]:
                del block["info"]
        pages.append(page)
        print("done", path.name, flush=True)
    return pages, failures, counts


def main():
    pages, failures, counts = build()
    for status, number in sorted(counts.items()):
        print(f"{number:4}  {status}")
    if failures:
        print("\nFAILED:\n" + "\n\n".join(failures))
        return 1
    text = "window.REFERENCE = " + json.dumps(pages, ensure_ascii=False, indent=1) + ";\n"
    if "--check" in sys.argv:
        same = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("reference.js is up to date" if same else "reference.js is OUT OF DATE")
        return 0 if same else 1
    OUT.write_text(text, encoding="utf-8")
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
