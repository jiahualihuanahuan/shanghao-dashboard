"""Shepherd M7 (Not Shanghao): volume vs 21-day average on T27 (volume proxy, not turnover)."""
from pathlib import Path
import pytest
from app import cards as cards_mod
from app.derived import compute_derived, vol_vs_avg
from app.panels import PANELS
from app.sources import yahoo
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ("nvda_vol21", "gold_miners_vol21")


def test_volume_parse_and_ratio():
    raw = b'{"chart":{"result":[{"meta":{"gmtoffset":0},"timestamp":[1767225600,1767312000,1767398400],' \
          b'"indicators":{"quote":[{"close":[1,2,null],"volume":[100,0,50]}]}}]}}'
    pts = yahoo.parse_volume(raw)
    assert [v for _, v in pts] == [100.0]  # zero volume and missing close dropped
    assert set(yahoo.VOLUME_SYMBOLS) == {"yv_nvda", "yv_aem", "yv_gfi", "yv_kgc", "yv_wpm", "yv_fnv", "yv_paas"}
    s = [(f"d{i:02d}", 10.0) for i in range(21)]
    assert vol_vs_avg(s) == [("d20", 1.0)]
    s[-1] = ("d20", 31.0)
    assert vol_vs_avg(s)[0][1] == pytest.approx(31.0 / (20 * 10 + 31) * 21)
    out = compute_derived({"yv_nvda": s}, only={"nvda_vol21"})
    assert out["nvda_vol21"][0][1] == pytest.approx(vol_vs_avg(s)[0][1])


def test_panel_attribution_and_cards_valid():
    p = next(p for p in PANELS if p["id"] == "volume_vs_21d")
    assert p["topic"] == "T27" and "Not Shanghao" in p["title"]
    assert [c["id"] for c in p["charts"]] == list(NEW)
    for c in p["charts"]:
        assert "not turnover" in c["title"]
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    all_ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, all_ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []
    for cid in NEW:
        assert "Not Shanghao" in cfg["cards"][cid]["attribution"]
        assert "VOLUME" in cfg["cards"][cid]["attribution"]
        assert any("TBD" in tr["name"] for tr in cfg["cards"][cid]["thresholds"])
    assert cfg["open_questions"]["Q61"]["status"] == "open"
    doc = (ROOT / "docs/core-volume-vs-21d.md").read_text(encoding="utf-8")
    assert "Q61" in doc and "Not Shanghao" in doc and ".srt" in doc and "no public link" in doc
