"""Setup doctor. Standard library only, so it runs before anything is installed.

    py lessons\\000-setup\\doctor.py
"""
import importlib
import sys
from pathlib import Path

PACKAGES = ["duckdb", "sqlglot", "pandas", "pytest"]


def main():
    bad = 0
    version = "%d.%d" % sys.version_info[:2]
    if sys.version_info >= (3, 9):
        print("OK       Python " + version)
    else:
        bad += 1
        print("MISSING  Python 3.9 or newer. You have " + version + ". Type: py install 3.13")
    root = Path(__file__).resolve().parents[2]
    if (root / "go.py").exists():
        print("OK       course folder")
    else:
        bad += 1
        print("MISSING  go.py. Extract the whole ZIP file, not one folder.")
    for name in PACKAGES:
        try:
            importlib.import_module(name)
            print("OK       package " + name)
        except Exception as error:  # a broken install also counts as missing
            bad += 1
            print("MISSING  package %s (%s)" % (name, type(error).__name__))
    if bad:
        print("\n%d thing(s) missing. In the course folder type: py -m pip install -r requirements.txt" % bad)
        return 1
    print("\nAll OK. Go to Step 2.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
