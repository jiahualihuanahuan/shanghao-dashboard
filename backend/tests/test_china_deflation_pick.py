"""Tests for T32 China deflation, PMI & money-supply pulse (Shanghao Jin; daily concept pick 2026-12-26).

Charts: China CPI & PPI YoY with the CPI-PPI gap, NBS manufacturing & non-manufacturing PMI, and M1 & M2 YoY with
the M1-M2 scissors. Source: Eastmoney data centre republishing NBS / PBOC monthly data, free, no key.
"""
import json
import re
from pathlib import Path

import yaml

from app.derived import DERIVED
from app.panels import PANELS
from app.sources import GROUPS, eastmoney_cn

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ["cn_cpi_ppi_yoy", "cn_pmi", "cn_money_pulse"]


def _doc(rows):
    return json.dumps({"success": True, "result": {"pages": 1, "data": rows}}).encode()


# ---------------------------------------------------------------- Eastmoney parser

def test_parse_cpi_sorted_and_skips_bad_rows():
    raw = _doc([
        {"REPORT_DATE": "2026-11-01 00:00:00", "NATIONAL_SAME": 0.6},
        {"REPORT_DATE": "2026-10-01 00:00:00", "NATIONAL_SAME": "0.7"},
        {"REPORT_DATE": "2026-09-01 00:00:00", "NATIONAL_SAME": None},      # missing value
        {"REPORT_DATE": "2026-08-01 00:00:00", "NATIONAL_SAME": "-"},       # non-numeric
        {"REPORT_DATE": None, "NATIONAL_SAME": 1.0},                          # missing date
        {"REPORT_DATE": "bad", "NATIONAL_SAME": 1.0},
        "not a row",
    ])
    out = eastmoney_cn.parse(raw, {"em_cn_cpi_yoy": "NATIONAL_SAME"})
    assert out["em_cn_cpi_yoy"] == [("2026-10-01", 0.7), ("2026-11-01", 0.6)]


def test_parse_empty_or_failed_report():
    assert eastmoney_cn.parse(b'{"success": false, "result": null}', {"x": "A"}) == {"x": []}
    assert eastmoney_cn.parse(b'{"result": {"data": []}}', {"x": "A"}) == {"x": []}


def test_fetch_all_series_and_survives_one_report_failing():
    files = {
        "RPT_ECONOMY_CPI": _doc([{"REPORT_DATE": "2026-11-01 00:00:00", "NATIONAL_SAME": 0.6}]),
        "RPT_ECONOMY_PPI": _doc([{"REPORT_DATE": "2026-11-01 00:00:00", "BASE_SAME": 5.3}]),
        "RPT_ECONOMY_PMI": _doc([{"REPORT_DATE": "2026-11-01 00:00:00", "MAKE_INDEX": 49.4, "NMAKE_INDEX": 49.7}]),
        "RPT_ECONOMY_CURRENCY_SUPPLY": _doc([{"REPORT_DATE": "2026-11-01 00:00:00", "BASIC_CURRENCY_SAME": 7.1,
                                              "CURRENCY_SAME": 4.2}]),
    }

    def get(url):
        for rep, body in files.items():
            if f"reportName={rep}&" in url:
                return body
        raise OSError("down")

    out = eastmoney_cn.fetch(get)
    assert {k: v[-1] for k, v in out.items()} == {
        "em_cn_cpi_yoy": ("2026-11-01", 0.6), "em_cn_ppi_yoy": ("2026-11-01", 5.3),
        "em_cn_pmi_mfg": ("2026-11-01", 49.4), "em_cn_pmi_nonmfg": ("2026-11-01", 49.7),
        "em_cn_m2_yoy": ("2026-11-01", 7.1), "em_cn_m1_yoy": ("2026-11-01", 4.2),
    }

    def get_no_pmi(url):
        if "RPT_ECONOMY_PMI" in url:
            raise OSError("down")
        return get(url)

    part = eastmoney_cn.fetch(get_no_pmi)
    assert "em_cn_pmi_mfg" not in part and "em_cn_cpi_yoy" in part and len(part) == 4

    try:
        eastmoney_cn.fetch(lambda url: (_ for _ in ()).throw(OSError("down")))
    except RuntimeError:
        pass
    else:
        raise AssertionError("expected RuntimeError when every report fails")


def test_eastmoney_source_registered_without_key():
    g = GROUPS["eastmoney_cn"]
    assert g["key"] is None
    assert {s[0] for s in g["series"]} == {
        "em_cn_cpi_yoy", "em_cn_ppi_yoy", "em_cn_pmi_mfg", "em_cn_pmi_nonmfg", "em_cn_m1_yoy", "em_cn_m2_yoy",
            "em_cn_fx_reserves", "em_cn_gold_reserves_usd"}


# ---------------------------------------------------------------- derived math

def test_cpi_ppi_gap_and_scissors_math():
    raw = {
        "em_cn_cpi_yoy": [("2026-10-01", 0.7), ("2026-11-01", 0.6)],
        "em_cn_ppi_yoy": [("2026-09-01", 5.0), ("2026-10-01", 5.7), ("2026-11-01", 5.3)],
        "em_cn_m1_yoy": [("2026-10-01", 4.4), ("2026-11-01", 4.2)],
        "em_cn_m2_yoy": [("2026-10-01", 7.1), ("2026-11-01", 7.1)],
    }
    gap = DERIVED["cn_cpi_ppi_gap"][6](raw)
    assert [(d, round(v, 2)) for d, v in gap] == [("2026-10-01", -5.0), ("2026-11-01", -4.7)]
    sc = DERIVED["cn_m1_m2_scissors"][6](raw)
    assert [(d, round(v, 2)) for d, v in sc] == [("2026-10-01", -2.7), ("2026-11-01", -2.9)]
    assert DERIVED["cn_cpi_ppi_gap"][6]({}) == []
    assert DERIVED["cn_m1_m2_scissors"][6]({"em_cn_m1_yoy": raw["em_cn_m1_yoy"]}) == []


# ---------------------------------------------------------------- panel, cards, config

def test_china_deflation_panel_structure():
    t32 = [p for p in PANELS if p["topic"] == "T32"]
    assert len(t32) == 1 and t32[0]["id"] == "china_deflation"
    assert "Shanghao" in t32[0]["title"] and "Not Shanghao" not in t32[0]["title"]
    assert [c["id"] for c in t32[0]["charts"]] == NEW
    for c in t32[0]["charts"]:
        assert c["indicator"] == "cn_deflation"
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    by_id = {c["id"]: c for c in t32[0]["charts"]}
    assert by_id["cn_cpi_ppi_yoy"]["series"] == ["em_cn_cpi_yoy", "em_cn_ppi_yoy", "cn_cpi_ppi_gap"]
    assert by_id["cn_pmi"]["series"] == ["em_cn_pmi_mfg", "em_cn_pmi_nonmfg"]
    assert by_id["cn_money_pulse"]["series"] == ["em_cn_m1_yoy", "em_cn_m2_yoy", "cn_m1_m2_scissors"]


def test_china_deflation_cards_attribution_and_open_questions():
    cfg = yaml.safe_load((CONFIG / "cards.yaml").read_text(encoding="utf-8"))
    for cid in NEW:
        card = cfg["cards"][cid]
        assert "Shanghao" in card["attribution"]
        assert "Not Shanghao" not in card["attribution"] and "ClearValue" not in card["attribution"]
        sh = [c for c in card["citations"] if not c.get("external")]
        assert sh, cid
        for c in sh:
            assert c.get("file") and c.get("at") and c.get("zh")
            assert not c.get("other_creator")
        assert any(th["value"] is None for th in card["thresholds"]), cid
        for th in card["thresholds"]:
            if th["value"] is not None:
                assert th.get("not_his") is True, cid
        assert set(card["open_questions"]) <= {"Q75", "Q76"}
    files = {c["file"] for c in cfg["cards"]["cn_cpi_ppi_yoy"]["citations"]}
    assert "市场概述2026年12月30日" in files
    assert "no longer show outright deflation" in cfg["cards"]["cn_cpi_ppi_yoy"]["how_to_read"]
    pmi_levels = [th["value"] for th in cfg["cards"]["cn_pmi"]["thresholds"]]
    assert 50 in pmi_levels
    for q in ("Q75", "Q76"):
        assert cfg["open_questions"][q]["status"] == "open"
        assert "Shanghao" in cfg["open_questions"][q]["question"]

    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    metrics = {"em_cn_cpi_yoy", "em_cn_ppi_yoy", "em_cn_pmi_mfg", "em_cn_pmi_nonmfg", "em_cn_m1_yoy",
               "em_cn_m2_yoy", "cn_cpi_ppi_gap", "cn_m1_m2_scissors"}
    assert not [r for r in rules if r["metric"] in metrics]


def test_china_deflation_indicator_keywords_valid_regex():
    ind = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))
    assert "T32" in ind["topics"]
    entry = ind["indicators"]["cn_deflation"]
    assert entry["topic"] == "T32"
    for kw in entry["keywords"]:
        assert not any(ord(ch) < 32 for ch in kw), repr(kw)
        re.compile(kw, re.I)
    assert r"\bM1\b" in entry["keywords"]


def test_china_deflation_doc_generated():
    doc = (ROOT / "docs" / "core-china-deflation-pmi-money.md").read_text(encoding="utf-8")
    assert "Shanghao" in doc and "Q75" in doc and "Q76" in doc and "T32" in doc
    assert "docs/core-china-deflation-pmi-money.md" in (ROOT / "README.md").read_text(encoding="utf-8")
