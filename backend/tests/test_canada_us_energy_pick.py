"""Shepherd M9 (Not Shanghao): Canada vs US energy price ratio on T25."""
from pathlib import Path
import pytest
from app import cards as cards_mod
from app.derived import DERIVED, compute_derived
from app.panels import PANELS
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"


def test_ratio_and_usd_conversion():
    assert DERIVED["xeg_xle_ratio"][5] == ["yh_xeg", "yh_xle"]
    assert DERIVED["xeg_xle_ratio_usd"][5] == ["yh_xeg", "yh_xle", "fx_usdcad"]
    base = {"yh_xeg": [("2026-01-02", 27.0)], "yh_xle": [("2026-01-02", 60.0)],
            "fx_usdcad": [("2026-01-02", 1.35)]}
    out = compute_derived(base, only={"xeg_xle_ratio", "xeg_xle_ratio_usd"})
    assert out["xeg_xle_ratio"][0][1] == pytest.approx(0.45)
    assert out["xeg_xle_ratio_usd"][0][1] == pytest.approx(27.0 / 1.35 / 60.0)


def test_panel_attribution_and_cards_valid():
    p = next(p for p in PANELS if p["id"] == "energy_rotation")
    c = next(c for c in p["charts"] if c["id"] == "xeg_xle_ratio")
    assert c["series"] == ["xeg_xle_ratio", "xeg_xle_ratio_usd"]
    assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"])
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    all_ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, all_ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []
    card = cfg["cards"]["xeg_xle_ratio"]
    assert "Not Shanghao" in card["attribution"]
    assert any("TBD" in tr["name"] for tr in card["thresholds"])
    assert cfg["open_questions"]["Q59"]["status"] == "open"
    doc = (ROOT / "docs/core-canada-us-energy.md").read_text(encoding="utf-8")
    assert "Q59" in doc and "Not Shanghao" in doc and ".srt" in doc and "no public link" in doc
