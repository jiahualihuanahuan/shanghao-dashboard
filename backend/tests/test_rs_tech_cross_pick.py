"""Shepherd M6 (Not Shanghao): tech relative strength & 60/200-day cross on T25."""
from pathlib import Path
import pytest
import yaml
from app import cards as cards_mod
from app.derived import DERIVED, compute_derived, ma_spread
from app.panels import PANELS
from app.sources import yahoo
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ("rs_xlk_spy", "rs_cross_60_200")


def _days(n):
    import datetime as dt
    d0 = dt.date(2025, 1, 1)
    return [(d0 + dt.timedelta(days=i)).isoformat() for i in range(n)]


def test_ma_spread_sign_follows_trend():
    ds = _days(260)
    up = [(d, 100.0 * (1.002 ** i)) for i, d in enumerate(ds)]
    dn = [(d, 100.0 * (0.998 ** i)) for i, d in enumerate(ds)]
    assert ma_spread(up)[-1][1] > 0
    assert ma_spread(dn)[-1][1] < 0
    assert len(ma_spread(up)) == 260 - 200 + 1


def test_symbols_and_wiring():
    assert yahoo.SYMBOLS["yh_xlk"][0] == "XLK"
    assert DERIVED["xlk_spy_rs"][5] == ["yh_xlk", "yh_spy"]
    ds = _days(230)
    base = {"yh_xlk": [(d, 150.0 * (1.003 ** i)) for i, d in enumerate(ds)],
            "yh_spy": [(d, 500.0) for d in ds]}
    out = compute_derived(base, only={"xlk_spy_rs", "xlk_spy_rs_cross"})
    assert out["xlk_spy_rs"][0][1] == pytest.approx(0.3)
    assert out["xlk_spy_rs_cross"][-1][1] > 0


def test_panel_attribution_and_cards_valid():
    p = next(p for p in PANELS if p["id"] == "energy_rotation")
    ids = [c["id"] for c in p["charts"]]
    # M6 charts are present and in order; later groups (M9+) may append after them.
    i = ids.index(NEW[0])
    assert ids[i:i + len(NEW)] == list(NEW)
    for c in p["charts"][i:i + len(NEW)]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    all_ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, all_ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []
    for cid in NEW:
        assert "Not Shanghao" in cfg["cards"][cid]["attribution"]
        assert any("TBD" in tr["name"] for tr in cfg["cards"][cid]["thresholds"])
    assert cfg["open_questions"]["Q58"]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if "spy_rs" in r["metric"]]
    doc = (ROOT / "docs/core-rs-tech-cross.md").read_text(encoding="utf-8")
    assert "Q58" in doc and "Not Shanghao" in doc
