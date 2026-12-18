"""Shepherd M5 (Not Shanghao): 200-day MA distance & Z-score for gold, miners, uranium, energy (T26)."""
from pathlib import Path
import pytest
import yaml
from app import cards as cards_mod
from app.derived import DERIVED, compute_derived, ma200_distance_pct, ma200_zscore
from app.panels import PANELS
from app.sources import yahoo
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ("gold_ma200", "gold_dist200", "gdx_ma200", "gdx_dist200", "uranium_ma200", "energy_ma200")
SERIES = ("gold_z200", "gold_dist200", "gdx_z200", "gdx_dist200", "ccj_dist200", "uun_z200", "uun_dist200",
          "wti_z200", "wti_dist200", "xle_z200", "xle_dist200", "xeg_z200", "xeg_dist200")


def test_yahoo_history_extended_to_2y():
    assert "range=2y" in yahoo.URL


def test_distance_and_zscore_definitions():
    s = [(f"2026-{1 + i // 28:02d}-{1 + i % 28:02d}", 100.0 + (i % 5)) for i in range(210)]
    dist = ma200_distance_pct(s)
    z = ma200_zscore(s)
    assert len(dist) == len(z) == 11
    # distance and Z-score share the same sign (both measure close vs MA200)
    for (_, dd), (_, zz) in zip(dist, z):
        assert (dd > 0) == (zz > 0) or abs(dd) < 1e-12
    flat = [(f"2026-{1 + i // 28:02d}-{1 + i % 28:02d}", 50.0) for i in range(205)]
    assert all(abs(v) < 1e-12 for _, v in ma200_distance_pct(flat))


def test_derived_series_wired_to_yahoo_inputs():
    expect = {"gold_z200": "yh_gold", "gold_dist200": "yh_gold", "gdx_z200": "yh_gdx", "gdx_dist200": "yh_gdx",
              "ccj_dist200": "yh_ccj", "uun_z200": "yh_uun", "uun_dist200": "yh_uun", "wti_z200": "yh_wti",
              "wti_dist200": "yh_wti", "xle_z200": "yh_xle", "xle_dist200": "yh_xle", "xeg_z200": "yh_xeg",
              "xeg_dist200": "yh_xeg"}
    for sid, dep in expect.items():
        assert DERIVED[sid][5] == [dep], sid
    base = {"yh_gold": [(f"2025-{1 + i // 28:02d}-{1 + i % 28:02d}", 2000.0 + i) for i in range(230)]}
    out = compute_derived(base, only={"gold_dist200"})["gold_dist200"]
    assert out and out[-1][1] > 0          # rising series -> above its 200-day average


def test_panel_attribution_and_cards_valid():
    p = next(p for p in PANELS if p["id"] == "ma200_commodities")
    assert p["topic"] == "T26"
    assert [c["id"] for c in p["charts"]] == list(NEW)
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []
    for cid in NEW:
        assert "Not Shanghao" in cfg["cards"][cid]["attribution"]
        assert any("TBD" in tr["name"] for tr in cfg["cards"][cid]["thresholds"])
    assert cfg["open_questions"]["Q57"]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"] in SERIES]
    doc = (ROOT / "docs/core-ma200-commodities.md").read_text(encoding="utf-8")
    assert "Q57" in doc and "Not Shanghao" in doc
