"""Check for lesson 065. Run it with: python go.py check"""
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import gitlesson_kit as git  # noqa: E402
import pybasics_kit as kit  # noqa: E402

WORK = Path(__file__).parent / "work.py"
FIRST = "print('Attendance report')\n"


def need(w, name):
    if not hasattr(w, name):
        raise kit.NotWritten(f"NOT WRITTEN YET: {name}. Write it in work.py.")
    return getattr(w, name)


def commands(w, step):
    result = need(w, f"step{step}_commands")()
    assert isinstance(result, list) and result, f"step{step}_commands() must return a list of git commands."
    return result


def build(w, folder, upto):
    """Make a practice repository and run the student's steps 1 to upto."""
    if shutil.which("git") is None:
        pytest.fail("Git is not on this computer. Install Git, or do this lesson on your own computer.")
    repo = git.Repo(folder)
    repo.write("report.py", FIRST)
    for c in commands(w, 1):
        repo.run(c)
    if upto >= 2:
        repo.write("secrets.env", "PASSWORD=not-a-real-password\n")
        repo.write("data/patients.csv", "id,name\n1,Invented Person\n")
        repo.write("notes.txt", "Run the report on Monday.\n")
        repo.write(".gitignore", need(w, "IGNORE_TEXT"))
        for c in commands(w, 2):
            repo.run(c)
    if upto >= 3:
        repo.write("report.py", "print('Daily attendance report')\n")
        for c in commands(w, 3):
            repo.run(c)
    if upto >= 4:
        repo.write("report.py", "print('broken'\n")
        repo.git("commit", "-am", "Break the report")
        repo.write("notes.txt", "asdfasdf\n")
        for c in commands(w, 4):
            repo.run(c)
    return repo


@pytest.fixture(scope="module")
def w():
    return kit.load_work(WORK)


def test_step1(w, tmp_path):
    repo = build(w, tmp_path, 1)
    assert repo.out("branch", "--show-current") == "main", "The branch must be main. Use git init -b main."
    assert repo.out("ls-files") == "report.py", "Commit report.py. git ls-files must show only report.py."
    assert repo.out("rev-list", "--count", "HEAD") == "1", "Make exactly 1 commit in step 1."


def test_step2(w, tmp_path):
    repo = build(w, tmp_path, 2)
    files = repo.out("ls-files").split()
    for secret in ("secrets.env", "data/patients.csv"):
        assert secret not in files, f"{secret} is in Git. It must never be there. Add a line to IGNORE_TEXT."
    assert ".gitignore" in files and "notes.txt" in files, "Commit .gitignore and notes.txt."
    assert repo.out("status", "--porcelain") == "", "git status still shows changes. Commit or ignore every file."


def test_step3(w, tmp_path):
    repo = build(w, tmp_path, 3)
    assert repo.out("branch", "--show-current") == "main", "End on the branch main."
    assert "fix-title" in repo.out("branch"), "Make a branch with the name fix-title."
    assert "Daily" in repo.read("report.py") and repo.out("status", "--porcelain") == "", (
        "main does not have the new title. Commit on fix-title, go to main, then merge.")


def test_step4(w, tmp_path):
    repo = build(w, tmp_path, 4)
    assert repo.read("notes.txt") == "Run the report on Monday.\n", "notes.txt still has the wrong text. Restore it."
    assert "Daily" in repo.read("report.py"), "report.py is still broken. Revert the last commit."
    log = repo.out("log", "--format=%s")
    assert "Break the report" in log, "Keep the history. Use git revert, not git reset."
    assert log.startswith("Revert"), "The newest commit must be the revert."
    assert repo.out("status", "--porcelain") == "", "git status still shows changes."


def test_step5(w, tmp_path):
    repo = build(w, tmp_path, 4)
    repo.git("switch", "-c", "by-site")
    repo.write("report.py", "print('Daily attendance report by site')\n")
    repo.git("commit", "-am", "Add site")
    repo.git("switch", "main")
    repo.write("report.py", "print('Daily attendance report 2026')\n")
    repo.git("commit", "-am", "Add year")
    resolved = need(w, "RESOLVED_TEXT")
    for command in commands(w, 5):
        is_merge = command.split()[1:2] == ["merge"]
        done = repo.run(command, may_fail=is_merge)
        if is_merge and done.returncode != 0:
            assert "CONFLICT" in done.stdout, f"The merge failed for another reason: {done.stderr.strip()}"
            repo.write("report.py", resolved)
    text = repo.read("report.py")
    assert "<<<<<<<" not in text and ">>>>>>>" not in text, "The conflict markers are still in report.py."
    assert "2026" in text and "by site" in text, "RESOLVED_TEXT must keep BOTH changes: 2026 and by site."
    compile(text, "report.py", "exec")
    assert len(repo.out("log", "-1", "--format=%p").split()) == 2, "Finish the merge with a commit."
    assert repo.out("status", "--porcelain") == "", "git status still shows changes."


def test_explain_it_back():
    words = kit.explain_words(WORK)
    assert words >= 40, f"Write at least 40 words after # EXPLAIN: in work.py. You wrote {words}."
