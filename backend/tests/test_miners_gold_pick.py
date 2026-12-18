"""Daily concept pick 2026-12-18: gold miners vs gold, a supplement to the Gold tab (T11).

Concept from the second creator (Shepherd Capital Markets, NOT Shanghao): the gold-miners / gold ratio and the
operating-leverage argument. Checks: GDX registered on Yahoo, gdx_gold_ratio = GDX / gold on aligned dates,
bilingual charts appended to the Gold tab, cards attributed to the second creator (never Shanghao), his 0.07 / 0.17
kept as observations only (no numeric level, because his chart is on another instrument scale), alert TBD with open
questions Q43/Q44 (numbered past the local ClearValue batch's Q28-Q42), no alert rule, and the core doc."""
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
NEW = ("gdx", "gdx_gold")


def _cfg():
    return cards_mod.load_cards_file(CONFIG / "cards.yaml")


def test_gdx_registered_on_yahoo():
    assert yahoo.SYMBOLS["yh_gdx"][0] == "GDX"
    assert DERIVED["gdx_gold_ratio"][5] == ["yh_gdx", "yh_gold"]


def test_ratio_is_gdx_over_gold_and_forward_fills_gold():
    base = {
        "yh_gdx": [("2026-12-15", 76.47), ("2026-12-16", 75.78), ("2026-12-17", 77.26)],
        # gold missing on 12-16: the previous gold close is carried forward
        "yh_gold": [("2026-12-15", 3738.1), ("2026-12-17", 3734.6)],
    }
    out = compute_derived(base, only={"gdx_gold_ratio"})["gdx_gold_ratio"]
    assert [d for d, _ in out] == ["2026-12-15", "2026-12-16", "2026-12-17"]
    assert out[0][1] == pytest.approx(76.47 / 3738.1)
    assert out[1][1] == pytest.approx(75.78 / 3738.1)
    assert out[2][1] == pytest.approx(77.26 / 3734.6)
    assert out[2][1] == pytest.approx(0.0207, abs=5e-5)          # ~0.021, not his chart's ~0.07


def test_ratio_rises_when_miners_beat_gold():
    base = {"yh_gdx": [("2026-01-02", 100.0), ("2026-01-05", 110.0)],
            "yh_gold": [("2026-01-02", 4000.0), ("2026-01-05", 4040.0)]}
    out = compute_derived(base, only={"gdx_gold_ratio"})["gdx_gold_ratio"]
    assert out[1][1] > out[0][1]


def test_ratio_skips_zero_gold_price():
    base = {"yh_gdx": [("2026-01-02", 100.0), ("2026-01-05", 101.0)],
            "yh_gold": [("2026-01-02", 0.0), ("2026-01-05", 4000.0)]}
    out = compute_derived(base, only={"gdx_gold_ratio"})["gdx_gold_ratio"]
    assert [d for d, _ in out] == ["2026-01-05"]


def test_charts_appended_to_gold_tab_bilingual():
    p = next(p for p in PANELS if p["id"] == "gold")
    assert p["topic"] == "T11"
    ids = [c["id"] for c in p["charts"]]
    assert ids[-2:] == list(NEW)
    for c in p["charts"][-2:]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    assert p["charts"][-1]["series"] == ["gdx_gold_ratio"]
    all_ids = [c["id"] for q in PANELS for c in q["charts"]]
    assert len(all_ids) == len(set(all_ids))
    topics = {q["topic"] for q in PANELS}
    assert not topics & {"T14", "T15", "T16", "T17", "T18", "T19"}   # no new tab; avoids the local ClearValue ids


def test_cards_attributed_to_second_creator_not_shanghao():
    cfg = _cfg()
    api = cards_mod.prepare(cfg, load_videos(CONFIG / "videos.csv"))
    for cid in NEW:
        c = api["cards"][cid]
        assert "Not Shanghao" in c["attribution"] and "second creator" in c["attribution"], cid
        oc = [ct for ct in c["citations"] if ct.get("other_creator")]
        assert oc and all(ct["file"].startswith("一个视频揭秘黄金") for ct in oc)
        assert all(not ct.get("creator") for ct in oc)       # Shepherd keeps the existing 'second creator' label
    assert {ct["at"] for ct in api["cards"]["gdx_gold"]["citations"] if ct.get("other_creator")} == \
        {"00:13:51", "00:14:18", "00:17:41"}
    urls = {ct.get("url") for cid in NEW for ct in api["cards"][cid]["citations"] if ct.get("external") and ct.get("url")}
    assert any("vaneck.com" in u for u in urls) and any("mining.com" in u for u in urls)


def test_his_levels_are_observations_only_and_alert_tbd():
    cfg = _cfg()
    thr = cfg["cards"]["gdx_gold"]["thresholds"]
    assert all(t["value"] is None for t in thr)              # nothing plotted as a level on this scale
    assert any("0.07" in t["name"] for t in thr) and any("0.17" in t["name"] for t in thr)
    assert any("TBD" in t["name"] for t in thr)
    assert {"Q43", "Q44"} <= set(cfg["cards"]["gdx_gold"]["open_questions"])
    assert cfg["open_questions"]["Q43"]["status"] == "open" and cfg["open_questions"]["Q44"]["status"] == "open"
    assert not ({f"Q{i}" for i in range(28, 43)} & set(cfg["open_questions"]))
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"] in ("gdx_gold_ratio", "yh_gdx")]


def test_cards_validate_against_panels():
    ids = {c["id"] for p in PANELS for c in p["charts"]}
    errs = cards_mod.validate(_cfg(), ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set())
    assert errs == []


def test_core_doc_mentions_miners_and_scale_caveat():
    doc = (ROOT / "docs" / "core-gold-real-rates.md").read_text(encoding="utf-8")
    assert "gold miners vs gold" in doc and "金矿股" in doc and "Q43" in doc
    assert "### gdx_gold - second creator, NOT Shanghao" in doc
