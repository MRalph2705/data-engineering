"""Run the student's own tests against their code, or against code with one planted bug (lessons 066 and 067)."""
import subprocess
import sys
import tempfile
from pathlib import Path


def run_tests(work, names, extra=""):
    """Copy work.py, add `extra` at the end, and run the named tests. Return (exit code, output).

    Exit code 0 means every test passed. Exit code 1 means a test failed. Other codes mean a test did not run.
    A name that is defined again in `extra` replaces the student's function while the tests run.
    """
    text = Path(work).read_text(encoding="utf-8") + "\n\n" + extra + "\n"
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "test_student.py").write_text(text, encoding="utf-8")
        (Path(tmp) / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
        done = subprocess.run([sys.executable, "-m", "pytest", *[f"test_student.py::{n}" for n in names], "-q", "-x",
                               "-p", "no:cacheprovider"], cwd=tmp, capture_output=True, text=True, timeout=60)
    return done.returncode, done.stdout + done.stderr


def passes(work, name):
    code, out = run_tests(work, [name])
    lines = [l for l in out.splitlines() if l.startswith("E ")]
    assert code == 0, f"Your test {name} does not pass on your own code. {lines[0] if lines else 'Run pytest on work.py.'}"
    assert "skipped" not in out and "xfail" not in out, f"The test {name} must run. Remove skip and xfail."


def must_fail(work, name, extra, bug):
    code, _ = run_tests(work, [name], extra)
    assert code == 1, f"Your test {name} did not find this bug: {bug}. Add an input that gives a different result with the bug."
