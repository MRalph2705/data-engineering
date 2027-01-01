"""Run YOUR work.py against YOUR OWN SQL Server.   py selftest.py localhost

It uses temporary tables only. It prints PASS, FAIL or NOT RUN. Never point it at a work server.
"""
import sys

import work
from data import BAD, FIRST, SECOND


def main(argv):
    if not argv:
        print("NOT RUN  give the server name, for example: py selftest.py localhost")
        return 2
    try:
        import pyodbc
    except ImportError:
        print("NOT RUN  pyodbc is not installed. Type: py -m pip install pyodbc")
        return 2
    try:
        conn = pyodbc.connect(work.connection_string(argv[0], "tempdb"), timeout=10)
    except Exception as error:
        print("NOT RUN  cannot connect: " + str(error)[:300])
        return 2
    failed = []

    def check(name, ok, detail=""):
        print(("PASS  " if ok else "FAIL  ") + name + (" " + str(detail) if detail else ""))
        if not ok:
            failed.append(name)

    def count():
        return conn.cursor().execute("SELECT COUNT(*) FROM [#Orders]").fetchone()[0]

    try:
        work.create_tables(conn)
        work.load_all(conn, FIRST)
        check("step 5 first load", count() == 1000, count())
        work.load_all(conn, SECOND)
        work.load_all(conn, SECOND)
        check("step 4 and 5 second run changes nothing", count() == 1100, count())
        north = work.region_total(conn, "north")
        try:
            work.load_all(conn, BAD)
            check("step 5 bad batch raises", False)
        except pyodbc.Error:
            check("step 5 bad batch raises", True)
        conn.commit()
        check("step 5 no half load", work.region_total(conn, "north") == north and count() == 1100)
        check("step 6 odd input", work.region_total(conn, "north' OR '1'='1") == 0)
        rows = count()
    except Exception as error:
        print("FAIL  your code stopped: %s: %s" % (type(error).__name__, str(error)[:300]))
        return 1
    finally:
        conn.close()
    if failed:
        print("FAIL live")
        return 1
    print("PASS live rows=%d north=%d" % (rows, north))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
