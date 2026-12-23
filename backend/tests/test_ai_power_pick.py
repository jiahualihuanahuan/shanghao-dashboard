"""Tests for the 2026-12-23 Shanghao daily concept pick: AI power & grid bottleneck supplement (T6)."""
import re
from pathlib import Path
import pytest
import yaml

from app import cards as cards_mod
from app.derived import compute_derived, deps_for
from app.panels import PANELS
from app.sources.fred import FRED
from app.sources.yahoo import SYMBOLS
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ["ai_power_basket", "ai_power_vs_semis", "us_electricity_cpi_yoy"]


def test_ai_power_sources_and_derived():
    for sid, sym in [("yh_gev", "GEV"), ("yh_be", "BE"), ("yh_grid", "GRID"), ("yh_xlu", "XLU")]:
        assert SYMBOLS[sid][0] == sym
    assert FRED["fred_cpi_elec"][0] == "CUSR0000SEHF01"

    assert set(deps_for("grid_smh_rs")) == {"yh_grid", "yh_smh"}
    assert set(deps_for("xlu_smh_rs")) == {"yh_xlu", "yh_smh"}
    assert set(deps_for("us_elec_cpi_yoy")) == {"fred_cpi_elec"}

    months = [
        ("2025-11-01", 300.112),
        ("2025-12-01", 301.0),
        ("2026-01-01", 302.0),
        ("2026-02-01", 303.0),
        ("2026-03-01", 304.0),
        ("2026-04-01", 305.0),
        ("2026-05-01", 305.5),
        ("2026-06-01", 306.0),
        ("2026-07-01", 306.5),
        ("2026-08-01", 307.0),
        ("2026-09-01", 306.199),
        ("2026-10-01", 309.088),
        ("2026-11-01", 311.324),
    ]
    out = compute_derived({
        "yh_grid": [("2026-12-21", 160.06)],
        "yh_xlu": [("2026-12-21", 42.84)],
        "yh_smh": [("2026-12-21", 465.93)],
        "fred_cpi_elec": months,
    })
    assert out["grid_smh_rs"] == [("2026-12-21", pytest.approx(160.06 / 465.93))]
    assert out["xlu_smh_rs"] == [("2026-12-21", pytest.approx(42.84 / 465.93))]
    assert out["us_elec_cpi_yoy"] == [("2026-11-01", pytest.approx((311.324 / 300.112 - 1.0) * 100.0))]


def test_t6_panel_cards_citations_and_no_invented_alerts():
    p = next(p for p in PANELS if p["id"] == "ai")
    assert p["topic"] == "T6"
    assert any("\u4e00" <= ch <= "\u9fff" for ch in p["title"])
    chart_ids = [c["id"] for c in p["charts"]]
    assert chart_ids == ["semis", "csp", "sw", "capex", "aicapex", *NEW]
    for cid in NEW:
        c = next(c for c in p["charts"] if c["id"] == cid)
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), cid
        assert c["indicator"] == "power_supply"

    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []

    for cid in NEW:
        card = cfg["cards"][cid]
        assert "Shanghao" in card["attribution"]
        assert "Not Shanghao" not in card["attribution"]
        assert any("TBD" in tr["name"] for tr in card["thresholds"])
        assert any(not cite.get("external") for cite in card["citations"]), cid
        assert any(cite.get("external") and cite.get("url") for cite in card["citations"]), cid

    assert "not Canadian" in cfg["cards"]["us_electricity_cpi_yoy"]["attribution"]
    assert cfg["open_questions"]["Q70"]["status"] == "open"
    assert cfg["open_questions"]["Q71"]["status"] == "open"

    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    new_metrics = {"yh_gev", "yh_be", "yh_grid", "yh_xlu", "fred_cpi_elec", "grid_smh_rs", "xlu_smh_rs", "us_elec_cpi_yoy"}
    assert not [r for r in rules if r["metric"] in new_metrics]

    ind = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))["indicators"]["power_supply"]
    assert ind["topic"] == "T6"
    for kw in ind["keywords"]:
        assert not any(ord(ch) < 32 for ch in kw), repr(kw)
        re.compile(kw, re.I)

    doc = (ROOT / "docs/core-ai-power-bottleneck.md").read_text(encoding="utf-8")
    assert "GEV" in doc and "Q70" in doc and "Q71" in doc
