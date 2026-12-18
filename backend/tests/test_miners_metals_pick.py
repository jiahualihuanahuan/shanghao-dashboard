"""Shepherd (Not Shanghao): Uranium & copper miners tab (T24)."""
from pathlib import Path
import pytest
import yaml
from app import cards as cards_mod
from app.derived import DERIVED, compute_derived
from app.panels import PANELS
from app.sources import yahoo
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ("ccj_z200", "uranium_miner_dd", "copper_miner_dd", "ivn_copper_ratio", "fcx_fair_value")


def test_yahoo_and_derived_miners():
    for sid, sym in [
        ("yh_ccj", "CCJ"), ("yh_uun", "U-UN.TO"), ("yh_copper", "HG=F"),
        ("yh_copx", "COPX"), ("yh_fcx", "FCX"), ("yh_ivn", "IVN.TO"),
    ]:
        assert yahoo.SYMBOLS[sid][0] == sym
    out = compute_derived({
        "yh_ivn": [("2026-12-16", 10.0)],
        "yh_copper": [("2026-12-16", 5.0)],
        "yh_copx": [("2026-12-15", 100.0), ("2026-12-16", 80.0)],
    }, only={"ivn_copper_ratio", "copx_drawdown_pct"})
    assert out["ivn_copper_ratio"] == [("2026-12-16", pytest.approx(2.0))]
    assert out["copx_drawdown_pct"][-1][1] == pytest.approx(-20.0)


def test_panel_attribution_and_cards_valid():
    p = next(p for p in PANELS if p["id"] == "miners_metals")
    assert p["topic"] == "T24"
    assert [c["id"] for c in p["charts"]] == list(NEW)
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []
    for cid in NEW:
        assert "Not Shanghao" in cfg["cards"][cid]["attribution"]
        assert any("TBD" in tr["name"] for tr in cfg["cards"][cid]["thresholds"])
    assert cfg["open_questions"]["Q53"]["status"] == "open"
    assert cfg["open_questions"]["Q54"]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"] in {"ccj_z200", "ivn_copper_ratio", "yh_fcx"}]
    doc = (ROOT / "docs/core-miners-metals.md").read_text(encoding="utf-8")
    assert "Q53" in doc and "Q54" in doc and "Not Shanghao" in doc
