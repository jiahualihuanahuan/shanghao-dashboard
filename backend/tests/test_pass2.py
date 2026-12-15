"""Transcript pass 2: 200-day Z-score/slope, Fed net liquidity, other-creator citations."""
import math
from pathlib import Path

from app import cards as cards_mod
from app import derived
from app.transcripts import load_videos

CONFIG = Path(__file__).resolve().parents[2] / "config"


def _days(vals):
    return [(f"2026-01-{1 + i // 28:02d}-{i % 28:02d}" if False else f"d{i:04d}", float(v)) for i, v in enumerate(vals)]


def test_ma200_zscore_constant_series_has_no_value_and_ramp_is_positive():
    assert derived.ma200_zscore(_days([100] * 250)) == []                 # stdev 0 -> undefined, not 0 or inf
    z = derived.ma200_zscore(_days(range(250)))                           # steadily rising: close above its mean
    assert len(z) == 51 and all(v > 1.5 for _, v in z)


def test_ma200_zscore_hand_value():
    s = _days([1.0] * 199 + [3.0])                                        # one spike above a flat base
    mean = (199 + 3) / 200
    sd = math.sqrt(((1 - mean) ** 2 * 199 + (3 - mean) ** 2) / 200)
    assert math.isclose(derived.ma200_zscore(s)[-1][1], (3 - mean) / sd)


def test_ma200_slope_sign():
    up = derived.ma200_slope(_days(range(1, 300)))
    down = derived.ma200_slope(_days(range(300, 1, -1)))
    assert up[-1][1] > 0 > down[-1][1]
    assert len(up) == 299 - 200 + 1 - 20


def test_net_liquidity_formula_uses_latest_prior_values():
    walcl = [("2026-01-07", 6_000_000.0), ("2026-01-14", 6_100_000.0)]    # $M
    tga = [("2026-01-05", 800.0), ("2026-01-10", 900.0)]                    # $bn
    rrp = [("2026-01-06", 100.0), ("2026-01-13", 50.0)]
    out = derived.net_liquidity(walcl, tga, rrp)
    assert out == [("2026-01-07", 6000.0 - 800.0 - 100.0), ("2026-01-14", 6100.0 - 900.0 - 50.0)]


def test_other_creator_citations_are_labelled_and_never_linked():
    videos = load_videos(CONFIG / "videos.csv")
    api = cards_mod.prepare(cards_mod.load_cards_file(CONFIG / "cards.yaml"), videos)
    n = 0
    for cid, c in api["cards"].items():
        for ct in c["citations"]:
            if ct.get("other_creator"):
                n += 1
                assert ct["external"] and ct["video_id"] is None and not ct.get("url") and ct["at"] and ct["file"]
    assert n >= 15
    for cid in ("bbb", "net_liq", "spx_z200", "spx_slope200"):             # new cards are never presented as Shanghao's view
        card = api["cards"][cid]
        assert card["coverage"] == "not_covered" and "Not Shanghao" in card["attribution"]
        assert all(ct.get("other_creator") for ct in card["citations"])
        assert card["threshold_status"] == "tbd"                            # no guessed levels


def test_validate_rejects_incomplete_other_creator_citation():
    videos = load_videos(CONFIG / "videos.csv")
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    from app.panels import PANELS
    ids = {c["id"] for p in PANELS for c in p["charts"]}
    cfg["cards"]["bbb"]["citations"][0].pop("at")
    errs = "\n".join(cards_mod.validate(cfg, ids, {v["date"] for v in videos.values()}, set()))
    assert "bbb: other-creator citation needs file, at and en" in errs


def test_open_questions_21_22_stay_open():
    oq = cards_mod.load_cards_file(CONFIG / "cards.yaml")["open_questions"]
    assert oq["Q21"]["status"] == "open" and oq["Q22"]["status"] == "open" and oq["Q18"]["status"] == "open"
