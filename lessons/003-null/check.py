"""Check for lesson 003. Run it with: python go.py check"""
import re
import pandas as pd
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import sqlbasics_kit as kit  # noqa: E402
import tsql_run  # noqa: E402

WORK = Path(__file__).parent / "work.sql"


@pytest.fixture(scope="module")
def run():
    return kit.run_steps(WORK)

def test_step_1_is_null(run):
    con, ans = run
    f = kit.answer(ans, 1)
    kit.columns(f, 1, ["ShipmentID", "OrderID", "Carrier"])
    s = kit.table(con, "Shipments")
    kit.rows(f, 1, int(s["carrier"].isna().sum()), "the shipments with no carrier. Did you write IS NULL?")


def test_step_2_not_dhl_or_null(run):
    con, ans = run
    f = kit.answer(ans, 2)
    kit.columns(f, 2, ["ShipmentID", "Carrier"])
    s = kit.table(con, "Shipments")
    kit.rows(f, 2, int(((s["carrier"] != "DHL") | s["carrier"].isna()).sum()), "not DHL, plus the rows with no carrier")


def test_step_3_counts(run):
    con, ans = run
    f = kit.answer(ans, 3)
    kit.columns(f, 3, ["AllRows", "WithCarrier", "WithFee"])
    s = kit.table(con, "Shipments")
    assert (int(f["allrows"][0]), int(f["withcarrier"][0]), int(f["withfee"][0])) == (len(s), int(s["carrier"].notna().sum()), int(s["extrafee"].notna().sum())), \
        "Step 3: use COUNT(*) for AllRows, COUNT(Carrier) for WithCarrier and COUNT(ExtraFee) for WithFee."


def test_step_4_replace_null(run):
    con, ans = run
    f = kit.answer(ans, 4)
    kit.columns(f, 4, ["ShipmentID", "Carrier", "FeePlusOne"])
    kit.rows(f, 4, 1, "OrderID 12 has one shipment")
    assert f["carrier"][0] == "Unknown", "Step 4: Carrier must show Unknown when it is NULL."
    kit.value(f, 4, "feeplusone", 1)


def test_step_5_sort_and_null(run):
    con, ans = run
    f = kit.answer(ans, 5)
    kit.columns(f, 5, ["ShipmentID", "ExtraFee"])
    s = kit.table(con, "Shipments").dropna(subset=["extrafee"]).sort_values(["extrafee", "shipmentid"]).head(3)
    assert f["shipmentid"].tolist() == s["shipmentid"].tolist(), "Step 5: you must see ShipmentID 90, 180, 270. Remove the NULL fees with IS NOT NULL."


def test_the_script_can_run_twice():
    con, _ = kit.run_steps(WORK)
    kit.run_steps(WORK, con)


def test_explain_it_back():
    words = tsql_run.explain_words(WORK)
    assert words >= 25, f"Write at least 25 words after -- EXPLAIN: in work.sql. You wrote {words}."


# ---- Step 6: the student's own problem, and the 4-line card
def test_step_6_my_problem():
    con = _my_con()

    def t(name):
        return tsql_run.table(con, name)

    try:
        got = t("Answer")
    except Exception:
        raise AssertionError("Step 6: save your result in a table named #Answer (SELECT ... INTO #Answer).")
    want = _expected(t)
    names = ['shipmentid', 'carriername', 'fee']
    assert list(got.columns) == names, f"Step 6: #Answer must have the columns ShipmentID, CarrierName, Fee. You have {', '.join(got.columns)}."
    assert len(got) == len(want), f"Step 6: #Answer must have {len(want)} rows. You have {len(got)}. Check your filters and your joins."
    assert _tidy(got, names) == _tidy(want, names), f"Step 6: the row count is right, but some values are not. Read the request again."


def test_step_6_card():
    text = WORK.read_text(encoding="utf-8")
    for line in ("understand", "plan", "carry out", "look back"):
        found = re.findall(rf"^--[ \t]*CARD[ \t]+{line}:(.*)$", text, re.MULTILINE | re.IGNORECASE)
        assert found and len(found[-1].split()) >= 3, f"Step 6: write at least 3 words after '-- CARD {line}:' in work.sql."


def _tidy(frame, names):
    out = frame[names].copy()
    for name in names:
        column = out[name]
        if "date" in name or "monthstart" in name:
            out[name] = pd.to_datetime(column).dt.strftime("%Y-%m-%d")
        elif name in ("status", "country", "carriername"):
            out[name] = column.astype(str)
        else:
            out[name] = pd.to_numeric(column).astype(float).round(2).fillna(-1)
    return sorted(out.itertuples(index=False, name=None))


def _expected(t):
    s = t("Shipments")
    s = s[s["carrier"].isna() | s["extrafee"].isna()]
    return pd.DataFrame({"shipmentid": s["shipmentid"], "carriername": s["carrier"].fillna("Unknown"),
                         "fee": s["extrafee"].astype(float).fillna(0)})


def _my_con():
    return kit.run_steps(WORK)[0]
