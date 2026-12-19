"""Daily pick 2026-12-19 (ClearValue, Not Shanghao): US labor slack & Fed rate-path pricing (T28)."""
import re
from pathlib import Path
import pytest
import yaml
from app import cards as cards_mod
from app.derived import DERIVED, compute_derived
from app.panels import PANELS
from app.sources import fred
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ("us_lfpr_epop", "us_u6_underemp", "us_u6_u3_wedge", "us_2y_ff_spread")


def test_fred_series_and_derived_calcs():
    assert fred.FRED["fred_civpart"][0] == "CIVPART"
    assert fred.FRED["fred_prime_epop"][0] == "LNS12300060"
    assert fred.FRED["fred_u6rate"][0] == "U6RATE"
    assert fred.FRED["fred_dgs2"][0] == "DGS2"
    for sid in ("fred_civpart", "fred_prime_epop", "fred_u6rate"):
        assert sid in fred.FULL_HISTORY
    assert DERIVED["u6_u3_wedge"][5] == ["fred_u6rate", "fred_unrate"]
    assert DERIVED["dgs2_ff_spread"][5] == ["fred_dgs2", "fred_fedfunds"]
    out = compute_derived({
        "fred_u6rate": [("2026-11-01", 7.5)],
        "fred_unrate": [("2026-11-01", 4.0)],
        "fred_dgs2": [("2026-12-17", 4.81)],
        "fred_fedfunds": [("2026-12-17", 4.14)],
    }, only={"u6_u3_wedge", "dgs2_ff_spread"})
    assert out["u6_u3_wedge"] == [("2026-11-01", pytest.approx(3.5))]
    assert out["dgs2_ff_spread"] == [("2026-12-17", pytest.approx(0.67))]


def test_t28_panel_attribution_cards_and_no_invented_alerts():
    p = next(p for p in PANELS if p["id"] == "us_labor_fed_path")
    assert p["topic"] == "T28"
    assert "ClearValue" in p["title"] and "not Shanghao" in p["title"]
    assert any("\u4e00" <= ch <= "\u9fff" for ch in p["title"])
    assert [c["id"] for c in p["charts"]] == list(NEW)
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]

    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []

    for cid in NEW:
        card = cfg["cards"][cid]
        assert "ClearValue" in card["attribution"] and "Not Shanghao" in card["attribution"]
        assert "not Canadian" in card["attribution"]
        assert any("TBD" in tr["name"] for tr in card["thresholds"])
        # No unrelated Shanghao citations on ClearValue cards
        assert all(cite.get("external") for cite in card["citations"]), cid
        assert any(cite.get("creator") == "ClearValue" and cite.get("other_creator") for cite in card["citations"]), cid

    assert cfg["open_questions"]["Q62"]["status"] == "open"
    assert cfg["open_questions"]["Q63"]["status"] == "open"

    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    new_metrics = {"fred_civpart", "fred_prime_epop", "fred_u6rate", "fred_dgs2", "u6_u3_wedge", "dgs2_ff_spread"}
    assert not [r for r in rules if r["metric"] in new_metrics]

    ind = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))["indicators"]["us_labor_fed_path"]
    assert ind["topic"] == "T28"
    for kw in ind["keywords"]:
        assert not any(ord(ch) < 32 for ch in kw), repr(kw)
        re.compile(kw, re.I)

    doc = (ROOT / "docs/core-us-labor-fed-path.md").read_text(encoding="utf-8")
    assert "ClearValue" in doc and "Q62" in doc and "Q63" in doc
