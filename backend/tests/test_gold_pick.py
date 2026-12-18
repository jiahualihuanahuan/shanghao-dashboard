"""Daily concept pick 2026-12-15: Gold tab (real yield, gold/real-yield correlation, gold/silver ratio).
Concepts come from the second creator (Shepherd Capital Markets, NOT Shanghao); every level must be sourced or TBD."""
import math
from pathlib import Path

import pytest

from app import cards as cards_mod, derived
from app.derived import DERIVED, rolling_corr, compute_derived
from app.panels import PANELS
from app.sources import fred, yahoo
from app.transcripts import load_videos

CONFIG = Path(__file__).resolve().parents[2] / "config"
GOLD_CARDS = ("gold", "real10y", "gold_real_corr", "gs_ratio")


def _cfg():
    return cards_mod.load_cards_file(CONFIG / "cards.yaml")


def test_gold_panel_exists_with_bilingual_title_and_all_cards():
    p = next(p for p in PANELS if p["id"] == "gold")
    assert "/" in p["title"] and any(ord(ch) > 0x4E00 for ch in p["title"])          # EN / 中文
    assert [c["id"] for c in p["charts"]] == ["gold", "real10y", "gold_real_corr", "gs_ratio", "gdx", "gdx_gold"]  # gdx* added 2026-12-18
    for c in p["charts"]:
        assert any(ord(ch) > 0x4E00 for ch in c["title"]), c["id"]


def test_new_series_are_registered_and_use_env_key_only():
    assert fred.FRED["fred_real10y"][0] == "DFII10"                                   # needs FRED_API_KEY like the others
    assert yahoo.SYMBOLS["yh_gold"][0] == "GC=F" and yahoo.SYMBOLS["yh_silver"][0] == "SI=F"
    assert "gold_silver_ratio" in DERIVED and "gold_real10y_corr60" in DERIVED
    src = (Path(__file__).resolve().parents[1] / "app" / "sources" / "fred.py").read_text(encoding="utf-8")
    assert "api_key=" in src and "FRED_API_KEY" in src                                # the key comes from the environment


def test_gold_silver_ratio_is_gold_over_silver_on_aligned_dates():
    base = {"yh_gold": [("2026-01-02", 4000.0), ("2026-01-05", 4200.0)],
            "yh_silver": [("2026-01-02", 50.0), ("2026-01-05", 60.0)]}
    out = compute_derived(base, only={"gold_silver_ratio"})["gold_silver_ratio"]
    assert out == [("2026-01-02", 80.0), ("2026-01-05", 70.0)]


def test_rolling_corr_pct_mode_and_default_unchanged():
    n = 70
    gold = [(f"2026-{1 + i // 28:02d}-{1 + i % 28:02d}", 100.0 * (1.01 ** i) * (1 + 0.01 * (-1) ** i)) for i in range(n)]
    # yield moves exactly opposite to gold's daily % change -> correlation -1 in pct mode
    pct = [0.0] + [gold[i][1] / gold[i - 1][1] - 1 for i in range(1, n)]
    y = [(gold[0][0], 2.0)]
    for i in range(1, n):
        y.append((gold[i][0], y[-1][1] - pct[i]))
    out = rolling_corr(gold, y, window=60, pct_a=True)
    assert out and all(v == pytest.approx(-1.0, abs=1e-9) for _, v in out)
    a = [(d, float(i * i)) for i, (d, _) in enumerate(gold)]
    b = [(d, float((i * 7) % 11)) for i, (d, _) in enumerate(gold)]
    assert rolling_corr(a, b)[-1][1] == pytest.approx(rolling_corr(a, b, pct_a=False)[-1][1])   # default = old behaviour


def test_gold_cards_are_labelled_not_shanghao_and_never_invent_levels():
    videos = load_videos(CONFIG / "videos.csv")
    cfg = _cfg()
    api = cards_mod.prepare(cfg, videos)
    for cid in GOLD_CARDS:
        c = api["cards"][cid]
        assert "Shanghao" in c["attribution"] and ("Not Shanghao" in c["attribution"] or "second creator" in c["attribution"])
        for t in c["thresholds"]:                       # a level is either null (TBD) or carries a source in this card
            if t["value"] is not None:
                assert c["citations"], cid
    for cid in ("gold", "real10y", "gold_real_corr"):
        assert api["cards"][cid]["threshold_status"] == "tbd"      # no sourced cut-off exists: TBD + open question
    gs = {t["value"] for t in api["cards"]["gs_ratio"]["thresholds"]}
    assert gs == {100, 70, 123}
    assert api["cards"]["gs_ratio"]["thresholds"][2]["not_his"] is True
    assert {"Q23", "Q24"} <= set(api["open_questions"]) and api["open_questions"]["Q23"]["status"] == "open"
    for cid in ("real10y", "gold_real_corr", "gs_ratio"):
        assert any(ct.get("other_creator") or ct.get("url") for ct in api["cards"][cid]["citations"])
        assert all(ct.get("url") for ct in api["cards"][cid]["citations"] if not ct.get("other_creator"))


def test_gold_cards_validate_against_the_panels():
    videos = load_videos(CONFIG / "videos.csv")
    ids = {c["id"] for p in PANELS for c in p["charts"]}
    errs = cards_mod.validate(_cfg(), ids, {v["date"] for v in videos.values()}, set())
    assert errs == []


def test_gs_ratio_alert_is_his_level_and_low_severity():
    import yaml
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    r = next(r for r in rules if r["id"] == "gs_ratio_ge_100")
    assert r["metric"] == "gold_silver_ratio" and r["threshold"] == 100 and r["severity"] == "low"
    assert "Not Shanghao" in r["basis"]
