"""Daily pick 2026-12-22 (ClearValue, Not Shanghao): US housing freeze, price cuts & builder pipeline (T16)."""
import re
from pathlib import Path
import pytest
import yaml
from app import cards as cards_mod
from app.derived import DERIVED, compute_derived
from app.panels import PANELS
from app.sources import fred, yahoo
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ("us_housing_dom", "us_price_cut_share", "us_housing_starts_permits", "us_homebuilders_dd")


def test_series_and_derived_calcs():
    assert fred.FRED["fred_housing_dom"][0] == "MEDDAYONMARUS"
    assert fred.FRED["fred_active_listings"][0] == "ACTLISCOUUS"
    assert fred.FRED["fred_price_reduced"][0] == "PRIREDCOUUS"
    assert fred.FRED["fred_housing_starts"][0] == "HOUST"
    assert fred.FRED["fred_building_permits"][0] == "PERMIT"
    for sid in ("fred_housing_dom", "fred_active_listings", "fred_price_reduced",
                "fred_housing_starts", "fred_building_permits"):
        assert sid in fred.FULL_HISTORY

    assert yahoo.SYMBOLS["yh_itb"][0] == "ITB"
    assert yahoo.SYMBOLS["yh_xhb"][0] == "XHB"

    assert DERIVED["us_price_cut_share"][5] == ["fred_price_reduced", "fred_active_listings"]
    assert DERIVED["itb_drawdown_pct"][5] == ["yh_itb"]
    assert DERIVED["xhb_drawdown_pct"][5] == ["yh_xhb"]

    out = compute_derived({
        "fred_price_reduced": [("2026-11-01", 346170.0)],
        "fred_active_listings": [("2026-11-01", 1161659.0)],
        "yh_itb": [("2026-06-01", 113.60), ("2026-12-21", 83.29)],
        "yh_xhb": [("2026-06-01", 121.40), ("2026-12-21", 94.93)],
    }, only={"us_price_cut_share", "itb_drawdown_pct", "xhb_drawdown_pct"})

    assert out["us_price_cut_share"] == [("2026-11-01", pytest.approx(346170.0 / 1161659.0 * 100.0))]
    assert out["itb_drawdown_pct"][-1] == ("2026-12-21", pytest.approx((83.29 / 113.60 - 1.0) * 100.0))
    assert out["xhb_drawdown_pct"][-1] == ("2026-12-21", pytest.approx((94.93 / 121.40 - 1.0) * 100.0))


def test_t16_supplement_cards_attribution_and_no_invented_alerts():
    p = next(p for p in PANELS if p["id"] == "housing")
    assert p["topic"] == "T16"
    chart_ids = [c["id"] for c in p["charts"]]
    assert chart_ids == [
        "us_mortgage_30y", "us_mortgage_spread", "us_home_prices_yoy", "us_housing_supply",
        "us_housing_dom", "us_price_cut_share", "us_housing_starts_permits", "us_homebuilders_dd",
    ]
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]

    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []

    for cid in NEW:
        card = cfg["cards"][cid]
        assert "ClearValue" in card["attribution"] and "Not Shanghao" in card["attribution"], cid
        assert "not Canadian" in card["attribution"], cid
        assert any("TBD" in tr["name"] and tr["value"] is None for tr in card["thresholds"]), cid
        # Must cite ClearValue transcript, never an unrelated Shanghao citation
        assert any(cite.get("creator") == "ClearValue" and cite.get("other_creator") for cite in card["citations"]), cid
        assert all(cite.get("external") for cite in card["citations"]), cid
        assert any(cite.get("url") for cite in card["citations"]), cid

    assert cfg["open_questions"]["Q68"]["status"] == "open"
    assert cfg["open_questions"]["Q69"]["status"] == "open"

    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    new_metrics = {
        "fred_housing_dom", "fred_active_listings", "fred_price_reduced",
        "fred_housing_starts", "fred_building_permits",
        "us_price_cut_share", "yh_itb", "yh_xhb", "itb_drawdown_pct", "xhb_drawdown_pct",
    }
    assert not [r for r in rules if r["metric"] in new_metrics]

    ind = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))["indicators"]["us_housing"]
    assert ind["topic"] == "T16"
    for kw in ind["keywords"]:
        assert not any(ord(ch) < 32 for ch in kw), repr(kw)
        re.compile(kw, re.I)

    doc = (ROOT / "docs/core-us-housing.md").read_text(encoding="utf-8")
    assert "MEDDAYONMARUS" in doc and "Q68" in doc and "Q69" in doc
