"""Shepherd M1 (Not Shanghao): Oil x CPI danger zone tab (T22)."""
from pathlib import Path
import pytest
import yaml
from app import cards as cards_mod
from app.derived import DERIVED, compute_derived
from app.panels import PANELS
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ("oil_yoy_danger", "cpi_sweet_spot", "ndx_oil_cpi_ctx")


def test_brent_and_cpi_yoy_calc():
    assert DERIVED["brent_yoy_pct"][5] == ["fred_brent"]
    assert DERIVED["us_cpi_yoy"][5] == ["fred_cpi"]
    out = compute_derived({
        "fred_brent": [("2025-12-15", 70.0), ("2026-06-15", 80.0), ("2026-12-16", 84.0)],
        "fred_cpi": [("2025-11-01", 300.0), ("2026-11-01", 312.0)],
    }, only={"brent_yoy_pct", "us_cpi_yoy"})
    assert out["brent_yoy_pct"] == [("2026-12-16", pytest.approx(20.0))]
    assert out["us_cpi_yoy"] == [("2026-11-01", pytest.approx(4.0))]


def test_panel_attribution_and_cards_valid():
    p = next(p for p in PANELS if p["id"] == "oil_cpi_danger")
    assert p["topic"] == "T22"
    assert [c["id"] for c in p["charts"]] == list(NEW)
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []
    for cid in NEW:
        c = cfg["cards"][cid]
        assert "Not Shanghao" in c["attribution"]
        assert any("TBD" in tr["name"] for tr in c["thresholds"])
    assert cfg["open_questions"]["Q51"]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"] in {"brent_yoy_pct", "us_cpi_yoy"}]
    doc = (ROOT / "docs/core-oil-cpi-danger.md").read_text(encoding="utf-8")
    assert "Q51" in doc and "Not Shanghao" in doc
