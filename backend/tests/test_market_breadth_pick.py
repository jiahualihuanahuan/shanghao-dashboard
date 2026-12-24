"""Tests for T30 Market breadth & concentration (Shepherd Capital Markets, Not Shanghao; daily pick 2026-12-24).

RSP (equal-weight S&P 500) vs SPY (cap-weight) and IWM (Russell 2000 small caps) are the free daily proxy for
constituent-level breadth, which has no reliable free daily feed. All US ETFs in USD, not Canadian.
"""
import re
from pathlib import Path

import yaml

from app.derived import DERIVED
from app.panels import PANELS
from app.sources import yahoo

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ["breadth_eq_vs_cap", "breadth_rsp_spy_ratio"]


def test_market_breadth_sources_registered():
    assert yahoo.SYMBOLS["yh_rsp"][0] == "RSP"
    assert yahoo.SYMBOLS["yh_iwm"][0] == "IWM"
    assert "yh_spy" in yahoo.SYMBOLS


def test_market_breadth_derived_math():
    dates = [f"2026-01-{d:02d}" for d in range(1, 4)]
    raw = {
        "yh_rsp": list(zip(dates, [200.0, 210.0, 220.0])),
        "yh_spy": list(zip(dates, [500.0, 500.0, 550.0])),
        "yh_iwm": list(zip(dates, [250.0, 240.0, 275.0])),
    }
    rsp = DERIVED["rsp_spy_ratio"][6](raw)
    iwm = DERIVED["iwm_spy_ratio"][6](raw)
    assert [round(v, 6) for _, v in rsp] == [0.4, 0.42, 0.4]
    assert [round(v, 6) for _, v in iwm] == [0.5, 0.48, 0.5]
    # A missing input series yields no points rather than an error.
    assert DERIVED["rsp_spy_ratio"][6]({"yh_spy": raw["yh_spy"]}) == []


def test_market_breadth_panel_and_cards():
    t30 = [p for p in PANELS if p["topic"] == "T30"]
    assert len(t30) == 1 and t30[0]["id"] == "market_breadth"
    assert "Not Shanghao" in t30[0]["title"]
    assert [c["id"] for c in t30[0]["charts"]] == NEW
    for c in t30[0]["charts"]:
        assert c["indicator"] == "market_breadth"
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]

    cfg = yaml.safe_load((CONFIG / "cards.yaml").read_text(encoding="utf-8"))
    for cid in NEW:
        card = cfg["cards"][cid]
        assert "Not Shanghao" in card["attribution"] and "Shepherd" in card["attribution"]
        assert "not Canadian" in card["attribution"]
        # Only second-creator transcript citations: no unrelated Shanghao citation.
        for cite in card["citations"]:
            assert cite.get("external") is True
            if "url" not in cite:
                assert cite.get("other_creator") is True
            assert "市场概述" not in cite["file"]
        assert any(th["value"] is None for th in card["thresholds"])
        for th in card["thresholds"]:
            if th["value"] is not None:
                assert th.get("not_his") is True
        assert card["open_questions"] == ["Q72"]
    assert "no reliable free daily" in cfg["cards"]["breadth_eq_vs_cap"]["how_to_read"]
    assert cfg["open_questions"]["Q72"]["status"] == "open"

    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"] in {"yh_rsp", "yh_iwm", "rsp_spy_ratio", "iwm_spy_ratio"}]


def test_market_breadth_indicator_keywords_valid_regex():
    ind = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))
    assert ind["topics"]["T30"]
    entry = ind["indicators"]["market_breadth"]
    assert entry["topic"] == "T30"
    for kw in entry["keywords"]:
        assert not any(ord(ch) < 32 for ch in kw), repr(kw)
        re.compile(kw, re.I)
    assert r"\bRSP\b" in entry["keywords"]


def test_market_breadth_doc_generated():
    doc = (ROOT / "docs" / "core-market-breadth.md").read_text(encoding="utf-8")
    assert "NOT Shanghao" in doc and "Q72" in doc and "RSP/SPY" in doc
