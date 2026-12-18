"""Shepherd (Not Shanghao): Energy positioning, oil beta & sector rotation tab (T25)."""
from pathlib import Path
import pytest
import yaml
from app import cards as cards_mod
from app.derived import DERIVED, compute_derived, rolling_beta
from app.panels import PANELS
from app.sources import cftc, yahoo
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ("cot_cl_mm", "energy_oil_beta", "rs_xlf_spy", "rs_xle_spy", "rs_gld_spy")


def test_cftc_disagg_wti_and_beta_calc():
    row = '"WTI-PHYSICAL - NEW YORK MERCANTILE EXCHANGE",261214,2026-12-14,067651,NYME,01,067,1846367,660817,273517,146508,573516,137594,140312,147987,275065'
    parsed = cftc.parse_disagg(row)
    assert parsed["cot_cl_mm_net"] == [("2026-12-14", pytest.approx(140312 - 147987))]
    days = [f"2026-01-{d:02d}" for d in range(1, 20)]
    bench, asset = [(days[0], 100.0)], [(days[0], 100.0)]
    for i, d in enumerate(days[1:], 1):
        r = 0.02 if i % 2 else -0.01
        bench.append((d, bench[-1][1] * (1.0 + r)))
        asset.append((d, asset[-1][1] * (1.0 + 2.0 * r)))
    b = rolling_beta(asset, bench, window=10)
    assert b and b[-1][1] == pytest.approx(2.0, abs=1e-6)
    for sid, sym in [("yh_xeg", "XEG.TO"), ("yh_xle", "XLE"), ("yh_gld", "GLD"), ("yh_spy", "SPY")]:
        assert yahoo.SYMBOLS[sid][0] == sym


def test_panel_attribution_and_cards_valid():
    p = next(p for p in PANELS if p["id"] == "energy_rotation")
    assert p["topic"] == "T25"
    assert [c["id"] for c in p["charts"]][:len(NEW)] == list(NEW)  # M6 appended rs_xlk_spy, rs_cross_60_200
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []
    for cid in NEW:
        assert "Not Shanghao" in cfg["cards"][cid]["attribution"]
        assert any("TBD" in tr["name"] for tr in cfg["cards"][cid]["thresholds"])
    assert cfg["open_questions"]["Q55"]["status"] == "open"
    assert cfg["open_questions"]["Q56"]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"] in {"cot_cl_mm_net", "xeg_oil_beta60", "xle_oil_beta60", "xlf_spy_rs", "xle_spy_rs", "gld_spy_rs"}]
    doc = (ROOT / "docs/core-energy-rotation.md").read_text(encoding="utf-8")
    assert "Q55" in doc and "Q56" in doc and "Not Shanghao" in doc
