"""Shepherd M11 (Not Shanghao): oil beta of Canadian holdings on T25."""
from pathlib import Path
import pytest
from app import cards as cards_mod
from app.derived import DERIVED, compute_derived
from app.panels import PANELS
from app.sources import yahoo
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"


def test_symbols_and_beta():
    assert yahoo.SYMBOLS["yh_zeo"][0] == "ZEO.TO"
    assert yahoo.SYMBOLS["yh_zut"][0] == "ZUT.TO"
    assert yahoo.SYMBOLS["yh_ppln"][0] == "PPLN.TO"
    assert yahoo.SYMBOLS["yh_uun"][0] == "U-UN.TO"
    import datetime as dt
    ds = [(dt.date(2025, 1, 1) + dt.timedelta(days=i)).isoformat() for i in range(120)]
    wti = [(d, 70.0 * (1.01 if i % 2 else 0.995) ** 1) for i, d in enumerate(ds)]
    # asset that moves twice as much as WTI in % terms each day
    asset, w = [], []
    pa, pw = 100.0, 70.0
    for i, d in enumerate(ds):
        r = 0.01 if i % 2 else -0.005
        if i:
            pw *= 1 + r
            pa *= 1 + 2 * r
        asset.append((d, pa))
        w.append((d, pw))
    out = compute_derived({"yh_zeo": asset, "yh_wti": w}, only={"zeo_oil_beta60"})
    assert out["zeo_oil_beta60"][-1][1] == pytest.approx(2.0, rel=1e-6)
    assert DERIVED["uun_oil_beta60"][5] == ["yh_uun", "yh_wti"]


def test_panel_attribution_and_cards_valid():
    p = next(p for p in PANELS if p["id"] == "energy_rotation")
    c = next(c for c in p["charts"] if c["id"] == "canada_oil_beta")
    assert c["series"] == ["xeg_oil_beta60", "zeo_oil_beta60", "zut_oil_beta60", "ppln_oil_beta60", "uun_oil_beta60"]
    assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"])
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    all_ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, all_ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []
    card = cfg["cards"]["canada_oil_beta"]
    assert "Not Shanghao" in card["attribution"]
    assert any("TBD" in tr["name"] for tr in card["thresholds"])
    assert cfg["open_questions"]["Q60"]["status"] == "open"
    doc = (ROOT / "docs/core-canada-oil-beta.md").read_text(encoding="utf-8")
    assert "Q60" in doc and "Not Shanghao" in doc and ".srt" in doc and "no public link" in doc
