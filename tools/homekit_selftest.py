"""Build the selftest.sql files of the HOME lab lessons (058 to 063) from one set of safe patterns.

    python tools/homekit_selftest.py            write lessons/04x-*/selftest.sql and print the PASS count of each

Why a generator: every check has the same shape, and one typo in T-SQL costs the student an hour.
Rules that the patterns follow (all T-SQL for SQL Server 2017):
- every line the student pastes starts with PASS, FAIL or NOT RUN;
- a missing database gives NOT RUN, not an error, because the database name is only used inside dynamic SQL;
- no semicolon sits before ELSE (that is a syntax error), so every branch uses BEGIN and END;
- the script only READS. It never creates, changes or drops anything.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AW = "AdventureWorks2017"
DW = "AdventureWorksDW2017"
LAB = "PracticeLab"


def q(text):
    """Double the single quotes, so the text can sit inside a T-SQL string literal."""
    return text.replace("'", "''")


class Selftest:
    def __init__(self, lesson, title, needs):
        self.lesson, self.title, self.needs = lesson, title, needs
        self.parts = []
        self.passes = 0

    def _add(self, text, passes=1):
        self.parts.append(text.strip("\n"))
        self.passes += passes

    def version(self):
        self._add("""
SET @pv = CAST(SERVERPROPERTY('ProductVersion') AS NVARCHAR(128));
SET @major = TRY_CONVERT(INT, LEFT(@pv, CHARINDEX(N'.', @pv + N'.') - 1));
PRINT 'INFO: ' + REPLACE(REPLACE(@@VERSION, CHAR(13), N' '), CHAR(10), N' ');
IF @major = 14
BEGIN
    PRINT 'PASS: the major version number is 14 (SQL Server 2017). ProductVersion is ' + @pv;
END
ELSE
BEGIN
    PRINT 'FAIL: the major version number is not 14. ProductVersion is ' + ISNULL(@pv, N'unknown') + '. Install SQL Server 2017.';
END
IF @@VERSION LIKE N'%SQL Server 2017%'
BEGIN
    PRINT 'PASS: @@VERSION names SQL Server 2017';
END
ELSE
BEGIN
    PRINT 'FAIL: @@VERSION does not name SQL Server 2017';
END""", passes=2)

    def edition(self):
        self._add("""
SET @ed = CAST(SERVERPROPERTY('Edition') AS NVARCHAR(128));
IF @ed LIKE N'Developer%' OR @ed LIKE N'Express%'
BEGIN
    PRINT 'PASS: the edition is free (' + @ed + ')';
END
ELSE
BEGIN
    PRINT 'FAIL: the edition is ' + ISNULL(@ed, N'unknown') + '. Use Developer or Express on your own computer. Never use a production edition.';
END""")

    def local(self):
        self._add("""
IF UPPER(CAST(SERVERPROPERTY('MachineName') AS NVARCHAR(128))) = UPPER(HOST_NAME())
BEGIN
    PRINT 'PASS: SQL Server runs on this computer (' + HOST_NAME() + ')';
END
ELSE
BEGIN
    PRINT 'FAIL: SSMS runs on ' + HOST_NAME() + ' but SQL Server runs on ' + CAST(SERVERPROPERTY('MachineName') AS NVARCHAR(128)) + '. STOP. Use only your own computer.';
END""")

    def sysadmin(self):
        self._add("""
IF IS_SRVROLEMEMBER(N'sysadmin') = 1
BEGIN
    PRINT 'PASS: your login is a member of the sysadmin role';
END
ELSE
BEGIN
    PRINT 'FAIL: your login is not a sysadmin. Add your Windows user as a SQL Server administrator.';
END""")

    def db_exists(self, db, what=None):
        what = what or f"the database {db} exists"
        self._add(f"""
IF DB_ID(N'{db}') IS NOT NULL
BEGIN
    PRINT 'PASS: {q(what)}';
END
ELSE
BEGIN
    PRINT 'FAIL: {q(what)}. Restore it first (lesson 058).';
END""")

    def scalar(self, label, db, sql, ok, fail_text):
        """Run one scalar query (it must use three-part names). PASS when `@n <ok>` is true."""
        self._add(f"""
IF DB_ID(N'{db}') IS NULL
BEGIN
    PRINT 'NOT RUN: {q(label)} (the database {db} is missing)';
END
ELSE
BEGIN
    BEGIN TRY
        SET @n = NULL;
        EXEC sys.sp_executesql N'SELECT @c = ({q(sql)});', N'@c BIGINT OUTPUT', @c = @n OUTPUT;
        IF @n {ok}
        BEGIN
            PRINT 'PASS: {q(label)}';
        END
        ELSE
        BEGIN
            PRINT 'FAIL: {q(label)}. {q(fail_text)}';
        END
    END TRY
    BEGIN CATCH
        PRINT 'FAIL: {q(label)}. Error ' + CAST(ERROR_NUMBER() AS VARCHAR(10)) + ': ' + ERROR_MESSAGE();
    END CATCH
END""")

    def rows(self, db, table):
        self.scalar(f"{table} in {db} has rows", db, f"SELECT COUNT_BIG(*) FROM {db}.{table}", "> 0",
                    "The table is empty or the restore is not complete.")

    def columns(self, db, table, cols):
        names = ", ".join(f"N'{c}'" for c in cols)
        self.scalar(f"{table} in {db} has the columns {', '.join(cols)}", db,
                    f"SELECT COUNT_BIG(*) FROM {db}.sys.columns WHERE object_id = OBJECT_ID(N'{db}.{table}') AND name IN ({names})",
                    f"= {len(cols)}", "A column is missing. List the real columns with sys.columns and tell your teacher.")

    def untouched(self, db):
        self.scalar(f"{db} has no table or index with Copy_ in its name (the original is not changed)", db,
                    f"SELECT (SELECT COUNT_BIG(*) FROM {db}.sys.tables WHERE name LIKE N'Copy[_]%') + "
                    f"(SELECT COUNT_BIG(*) FROM {db}.sys.indexes WHERE name LIKE N'%Copy[_]%')", "= 0",
                    "You created a copy object in the original database. Drop it. Make copies only in PracticeLab.")

    def render(self):
        head = f"""-- selftest.sql for lesson {self.lesson}: {self.title}
-- Where: HOME. Run this on YOUR OWN computer only. It only READS. It changes nothing.
-- How: open this file in SSMS, press F5, open the Messages tab, copy every PASS, FAIL and NOT RUN line into work.md.
-- {self.needs}
-- Meaning: PASS = the check is true. FAIL = the check is false (fix it). NOT RUN = the check could not start (a step is missing).
-- This script cannot run in the course repo. It needs a real SQL Server 2017.
USE master;
GO
SET NOCOUNT ON;
DECLARE @n BIGINT, @pv NVARCHAR(128), @major INT, @ed NVARCHAR(128);
"""
        tail = "\nPRINT 'DONE: copy every PASS, FAIL and NOT RUN line from this tab into work.md.';\nGO\n"
        return head + "\n\n".join(self.parts) + "\n" + tail


def build():
    out = {}

    s = Selftest("041", "home setup", "Needs: SQL Server 2017, AdventureWorks2017 and AdventureWorksDW2017 restored.")
    s.version(); s.edition(); s.local(); s.sysadmin()
    s.db_exists(AW); s.db_exists(DW)
    s.rows(AW, "Sales.SalesOrderHeader"); s.rows(AW, "Sales.SalesOrderDetail")
    for t in ("dbo.FactInternetSales", "dbo.DimCustomer", "dbo.DimProduct", "dbo.DimDate"):
        s.rows(DW, t)
    out["058-home-setup"] = s

    s = Selftest("059", "actual plans", "Needs: AdventureWorks2017. The lesson only reads from it.")
    s.version(); s.db_exists(AW)
    s.columns(AW, "Sales.SalesOrderDetail", ["SalesOrderID", "SalesOrderDetailID", "OrderQty", "ProductID", "UnitPrice"])
    s.rows(AW, "Sales.SalesOrderDetail")
    s.scalar("the index IX_SalesOrderDetail_ProductID exists on Sales.SalesOrderDetail", AW,
             f"SELECT COUNT_BIG(*) FROM {AW}.sys.indexes WHERE object_id = OBJECT_ID(N'{AW}.Sales.SalesOrderDetail') AND name = N'IX_SalesOrderDetail_ProductID'",
             "= 1", "The key lookup step needs this index. Tell your teacher.")
    s.scalar("you have the SHOWPLAN permission in AdventureWorks2017", AW,
             f"SELECT CAST(HAS_PERMS_BY_NAME(N'{AW}', N'DATABASE', N'SHOWPLAN') AS BIGINT)", "= 1",
             "Without SHOWPLAN, SSMS cannot show an actual plan. Ask the owner of your own SQL Server (you) to grant it.")
    out["059-actual-plans"] = s

    s = Selftest("043", "permanent indexes", "Run it AFTER the cleanup step. Needs: AdventureWorks2017 and PracticeLab.")
    s.version(); s.local(); s.sysadmin(); s.db_exists(AW)
    s.columns(AW, "Sales.SalesOrderDetail", ["SalesOrderID", "SalesOrderDetailID", "OrderQty", "ProductID", "UnitPrice"])
    s.untouched(AW)
    s.db_exists(LAB, "the practice database PracticeLab exists")
    s.scalar("PracticeLab has no table named Copy_ (the cleanup is done)", LAB,
             f"SELECT COUNT_BIG(*) FROM {LAB}.sys.tables WHERE name LIKE N'Copy[_]%'", "= 0", "Drop the copy table (the cleanup step).")
    out["060-permanent-indexes"] = s

    s = Selftest("044", "statistics and Query Store", "Run it AFTER the cleanup step. Leave Query Store ON until you run it.")
    s.version(); s.local(); s.sysadmin(); s.db_exists(AW); s.untouched(AW)
    s.db_exists(LAB, "the practice database PracticeLab exists")
    s.scalar("AUTO_UPDATE_STATISTICS is ON again in PracticeLab", LAB,
             f"SELECT COUNT_BIG(*) FROM sys.databases WHERE name = N'{LAB}' AND is_auto_update_stats_on = 1", "= 1",
             "Turn it back on: ALTER DATABASE PracticeLab SET AUTO_UPDATE_STATISTICS ON;")
    s.scalar("PracticeLab has no table named Copy_ (the cleanup is done)", LAB,
             f"SELECT COUNT_BIG(*) FROM {LAB}.sys.tables WHERE name LIKE N'Copy[_]%'", "= 0", "Drop the copy tables (the cleanup step).")
    s.scalar("the procedure usp_SalesByProduct is dropped", LAB,
             f"SELECT COUNT_BIG(*) FROM {LAB}.sys.procedures WHERE name = N'usp_SalesByProduct'", "= 0", "Drop the procedure (the cleanup step).")
    s.scalar("Query Store is READ_WRITE in PracticeLab", LAB,
             f"SELECT COUNT_BIG(*) FROM {LAB}.sys.database_query_store_options WHERE actual_state_desc = N'READ_WRITE'", "= 1",
             "Turn Query Store on: ALTER DATABASE PracticeLab SET QUERY_STORE = ON (OPERATION_MODE = READ_WRITE);")
    out["061-statistics-and-query-store"] = s

    s = Selftest("045", "partitioning and columnstore", "Run it AFTER the cleanup step. Needs: AdventureWorksDW2017 and PracticeLab.")
    s.version(); s.local(); s.sysadmin(); s.db_exists(DW)
    s.columns(DW, "dbo.FactInternetSales", ["OrderDateKey", "ProductKey", "SalesAmount", "OrderQuantity", "SalesOrderNumber", "SalesOrderLineNumber"])
    s.scalar("OrderDateKey of dbo.FactInternetSales is an int column (the partition function uses int)", DW,
             f"SELECT COUNT_BIG(*) FROM {DW}.sys.columns AS c JOIN {DW}.sys.types AS t ON t.user_type_id = c.user_type_id "
             f"WHERE c.object_id = OBJECT_ID(N'{DW}.dbo.FactInternetSales') AND c.name = N'OrderDateKey' AND t.name = N'int'", "= 1",
             "Use the type of the column in CREATE PARTITION FUNCTION and tell your teacher.")
    s.rows(DW, "dbo.FactInternetSales"); s.untouched(DW)
    s.db_exists(LAB, "the practice database PracticeLab exists")
    s.scalar("PracticeLab has no table named Copy_ (the cleanup is done)", LAB,
             f"SELECT COUNT_BIG(*) FROM {LAB}.sys.tables WHERE name LIKE N'Copy[_]%'", "= 0", "Drop the copy tables (the cleanup step).")
    s.scalar("the partition function pf_Copy_OrderDate is dropped", LAB,
             f"SELECT COUNT_BIG(*) FROM {LAB}.sys.partition_functions WHERE name = N'pf_Copy_OrderDate'", "= 0", "Drop the scheme first, then the function.")
    s.scalar("the partition scheme ps_Copy_OrderDate is dropped", LAB,
             f"SELECT COUNT_BIG(*) FROM {LAB}.sys.partition_schemes WHERE name = N'ps_Copy_OrderDate'", "= 0", "Drop the tables first, then the scheme.")
    out["062-partitioning-and-columnstore"] = s

    s = Selftest("063", "the AdventureWorksDW star schema", "Needs: AdventureWorksDW2017. The lesson only reads from it.")
    s.version(); s.db_exists(DW)
    s.columns(DW, "dbo.FactInternetSales", ["SalesOrderNumber", "SalesOrderLineNumber", "CustomerKey", "ProductKey", "OrderDateKey", "SalesAmount"])
    s.rows(DW, "dbo.FactInternetSales")
    s.columns(DW, "dbo.DimCustomer", ["CustomerKey"])
    s.scalar("FactInternetSales has foreign keys to other tables", DW,
             f"SELECT COUNT_BIG(*) FROM {DW}.sys.foreign_keys WHERE parent_object_id = OBJECT_ID(N'{DW}.dbo.FactInternetSales')", "> 0",
             "No foreign keys found. You can still do the lesson. Find the dimensions by the column names ending in Key.")
    s.scalar("DimCustomer has one identity column (a surrogate key)", DW,
             f"SELECT COUNT_BIG(*) FROM {DW}.sys.columns WHERE object_id = OBJECT_ID(N'{DW}.dbo.DimCustomer') AND is_identity = 1", "= 1",
             "Look at the columns of DimCustomer and tell your teacher what you see.")
    s.scalar("at least one table has both a StartDate and an EndDate column", DW,
             f"SELECT COUNT_BIG(*) FROM (SELECT object_id FROM {DW}.sys.columns WHERE name IN (N'StartDate', N'EndDate') GROUP BY object_id HAVING COUNT(DISTINCT name) = 2) AS x",
             "> 0", "No slowly changing candidate found. Search the column names for dates with Start or End in the name.")
    out["063-dimensional-model-adventureworksdw"] = s
    return out


def main():
    for folder, selftest in build().items():
        target = ROOT / "lessons" / folder / "selftest.sql"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(selftest.render(), encoding="utf-8", newline="\n")
        print(f"{folder}: {selftest.passes} PASS lines when everything is right")
    return 0


if __name__ == "__main__":
    sys.exit(main())
