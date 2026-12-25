"""Tests for T31 Yen carry trade (ClearValue, NOT Shanghao; daily concept pick 2026-12-25).

Charts: US-Japan 10Y / 2Y yield gaps (carry incentive), USD/JPY & Nikkei rebased, and Japan's holdings of
US Treasuries (TIC Table 5). Sources: Japan MOF daily JGB yields, Yahoo, US Treasury, TIC - all free, no key.
US & Japan data, not Canadian.
"""
import re
from pathlib import Path

import yaml

from app.derived import DERIVED
from app.panels import PANELS
from app.sources import GROUPS, mof_jgb, tic

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ["yen_carry_rate_gap", "yen_carry_fx", "yen_carry_japan_ust"]

MOF_HEADER = "Interest Rate,,,,,,,,,,,,,,,(Unit : %)\nDate,1Y,2Y,3Y,4Y,5Y,6Y,7Y,8Y,9Y,10Y,15Y,20Y,25Y,30Y,40Y\n"


def _mof_row(d, y2, y10):
    cols = ["0"] * 15
    cols[1] = str(y2)   # 2Y -> row index 2
    cols[9] = str(y10)  # 10Y -> row index 10
    return d + "," + ",".join(cols)


# ---------------------------------------------------------------- MOF JGB parser

def test_mof_parse_columns_and_skips_bad_rows():
    text = (MOF_HEADER
            + _mof_row("2026/12/1", 1.81, 2.724) + "\n"
            + _mof_row("2026/12/2", "-", 2.783) + "\n"      # missing 2Y -> skipped for 2Y only
            + "2026/12/3,1,2\n"                              # too short -> skipped
            + ",,,,,,,,,,,,,,,\n"                            # blank footer row
            + '"  note",,,,,,,,,,,,,,,\n')
    out = mof_jgb.parse(text)
    assert out["mof_jgb10y"] == {"2026-12-01": 2.724, "2026-12-02": 2.783}
    assert out["mof_jgb2y"] == {"2026-12-01": 1.81}


def test_mof_fetch_merges_history_and_current_month_current_wins():
    hist = MOF_HEADER + _mof_row("2026/11/27", 1.761, 2.709) + "\n" + _mof_row("2026/11/30", 1.804, 2.710) + "\n"
    cur = ("Interest Rate (December 2026),,,,,,,,,,,,,,,(Unit : %)\n" + MOF_HEADER.split("\n", 1)[1]
           + _mof_row("2026/11/30", 1.805, 2.711) + "\n"      # overlap: current-month file wins
           + _mof_row("2026/12/24", 1.892, 2.774) + "\n")
    files = {mof_jgb.URL_HISTORY: hist, mof_jgb.URL_CURRENT: cur}
    out = mof_jgb.fetch(lambda url: files[url].encode())
    assert out["mof_jgb10y"] == [("2026-11-27", 2.709), ("2026-11-30", 2.711), ("2026-12-24", 2.774)]
    assert out["mof_jgb2y"][-1] == ("2026-12-24", 1.892)
    assert [d for d, _ in out["mof_jgb10y"]] == sorted(d for d, _ in out["mof_jgb10y"])


def test_mof_fetch_survives_one_file_failing_and_trims_history():
    hist = MOF_HEADER + _mof_row("2010/1/4", 0.1, 1.3) + "\n" + _mof_row("2026/11/30", 1.804, 2.710) + "\n"

    def get_hist_only(url):
        if url == mof_jgb.URL_CURRENT:
            raise OSError("current-month file unavailable")
        return hist.encode()

    out = mof_jgb.fetch(get_hist_only)
    # KEEP_DAYS (~2 years) drops the 2010 row.
    assert out["mof_jgb10y"] == [("2026-11-30", 2.710)]

    def get_none(url):
        raise OSError("offline")

    try:
        mof_jgb.fetch(get_none)
    except RuntimeError:
        pass
    else:
        raise AssertionError("expected RuntimeError when both MOF files fail")


def test_mof_and_tic_sources_registered():
    assert GROUPS["mof_jgb"]["key"] is None and GROUPS["tic"]["key"] is None
    ids = {s[0] for s in GROUPS["mof_jgb"]["series"]}
    assert ids == {"mof_jgb2y", "mof_jgb10y"}
    assert [s[0] for s in GROUPS["tic"]["series"]] == ["tic_japan_ust"]


# ---------------------------------------------------------------- TIC Table 5 parser

TIC = (
    "Table 5: Major Foreign Holders of Treasury Securities\t\t\t\n"
    "Holdings at end of time period\t\t\t\n"
    "Billions of dollars\t\t\t\n"
    "\t\t\t\n"
    "Country\t2026-10\t2026-09\t2026-08\n"
    "Japan\t1094.0\t1063.1\t1,068.3\n"
    "United Kingdom\t944.9\t985.8\t994.5\n"
    "Country\t2026-10\t2026-09\t2026-08\n"
    "Japan\t1.0\t1.0\t1.0\n"
)


def test_tic_parse_japan_row_sorted_oldest_first():
    pts = tic.parse(TIC)
    assert pts == [("2026-08-01", 1068.3), ("2026-09-01", 1063.1), ("2026-10-01", 1094.0)]


def test_tic_parse_missing_japan_and_fetch_error():
    assert tic.parse("Country\t2026-10\nChina, Mainland\t558.7\n") == []
    assert tic.parse("") == []
    try:
        tic.fetch(lambda url: b"nothing here")
    except RuntimeError:
        pass
    else:
        raise AssertionError("expected RuntimeError when the Japan row is missing")
    assert tic.fetch(lambda url: TIC.encode())["tic_japan_ust"][-1] == ("2026-10-01", 1094.0)


# ---------------------------------------------------------------- derived spreads

def test_yen_carry_spread_math_forward_fills_us_yield():
    raw = {
        # MOF dates are Tokyo days; 2026-12-22 has no US print -> use the latest prior US value.
        "mof_jgb10y": [("2026-12-21", 2.744), ("2026-12-22", 2.754), ("2026-12-24", 2.774)],
        "us10y": [("2026-12-21", 5.010), ("2026-12-23", 5.028), ("2026-12-24", 5.028)],
        "mof_jgb2y": [("2026-12-23", 1.883), ("2026-12-24", 1.892)],
        "ust_2y": [("2026-12-23", 4.86), ("2026-12-24", 4.85)],
    }
    s10 = DERIVED["us_jp_10y_spread"][6](raw)
    assert [(d, round(v, 3)) for d, v in s10] == [
        ("2026-12-21", 2.266), ("2026-12-22", 2.256), ("2026-12-24", 2.254)]
    s2 = DERIVED["us_jp_2y_spread"][6](raw)
    assert [(d, round(v, 3)) for d, v in s2] == [("2026-12-23", 2.977), ("2026-12-24", 2.958)]
    # Japan dates before any US observation are skipped; missing inputs give no points, not an error.
    early = {"mof_jgb10y": [("2026-12-18", 2.7), ("2026-12-24", 2.774)], "us10y": [("2026-12-21", 5.01)]}
    assert [d for d, _ in DERIVED["us_jp_10y_spread"][6](early)] == ["2026-12-24"]
    assert DERIVED["us_jp_10y_spread"][6]({"us10y": raw["us10y"]}) == []
    assert DERIVED["us_jp_2y_spread"][6]({}) == []


# ---------------------------------------------------------------- panel, cards, config

def test_yen_carry_panel_structure():
    t31 = [p for p in PANELS if p["topic"] == "T31"]
    assert len(t31) == 1 and t31[0]["id"] == "yen_carry"
    assert "ClearValue" in t31[0]["title"] and "Not Shanghao" in t31[0]["title"]
    assert [c["id"] for c in t31[0]["charts"]] == NEW
    for c in t31[0]["charts"]:
        assert c["indicator"] == "yen_carry"
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    by_id = {c["id"]: c for c in t31[0]["charts"]}
    assert by_id["yen_carry_rate_gap"]["series"] == ["us_jp_10y_spread", "us_jp_2y_spread"]
    assert by_id["yen_carry_japan_ust"]["series"] == ["tic_japan_ust"]


def test_yen_carry_cards_attribution_and_open_questions():
    cfg = yaml.safe_load((CONFIG / "cards.yaml").read_text(encoding="utf-8"))
    for cid in NEW:
        card = cfg["cards"][cid]
        assert "ClearValue" in card["attribution"] and "Not Shanghao" in card["attribution"]
        assert "not Canadian" in card["attribution"]
        assert "ClearValue" in card["his_view"]
        cites = card["citations"]
        cv = [c for c in cites if "creator" in c]
        assert cv, cid
        for c in cites:
            assert c.get("external") is True
            assert "\u5e02\u573a\u6982\u8ff0" not in c["file"] and "\u5e02\u573a\u6982\u7387" not in c["file"]
            assert "date" not in c  # no Shanghao-style dated transcript citation
        for c in cv:
            assert c.get("other_creator") is True and c["creator"] == "ClearValue"
            assert "ClearValue" in c["file"]
        assert any(th["value"] is None for th in card["thresholds"])
        for th in card["thresholds"]:
            if th["value"] is not None:
                assert th.get("not_his") is True
        assert set(card["open_questions"]) <= {"Q73", "Q74"}
    assert cfg["cards"]["yen_carry_japan_ust"]["open_questions"] == ["Q74"]
    for q in ("Q73", "Q74"):
        assert cfg["open_questions"][q]["status"] == "open"
        assert "ClearValue" in cfg["open_questions"][q]["question"]

    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    metrics = {"us_jp_10y_spread", "us_jp_2y_spread", "tic_japan_ust", "mof_jgb10y", "mof_jgb2y"}
    assert not [r for r in rules if r["metric"] in metrics]


def test_yen_carry_indicator_keywords_valid_regex():
    ind = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))
    assert "ClearValue" in ind["topics"]["T31"]
    entry = ind["indicators"]["yen_carry"]
    assert entry["topic"] == "T31"
    for kw in entry["keywords"]:
        assert not any(ord(ch) < 32 for ch in kw), repr(kw)
        re.compile(kw, re.I)
    assert r"\bJGB\b" in entry["keywords"]


def test_yen_carry_doc_generated():
    doc = (ROOT / "docs" / "core-yen-carry-trade.md").read_text(encoding="utf-8")
    assert "NOT Shanghao" in doc and "Q73" in doc and "Q74" in doc and "ClearValue" in doc
