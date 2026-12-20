"""Daily concept pick 2026-12-16: Europe & France spread tab (T12), Shanghao's France-Germany 10Y spread (OAT-Bund).

Checks: bilingual tab, monthly OECD series through the existing keyed FRED adapter, spread in bp, observed levels
labelled as observations (not rules), alert TBD + open question Q25, monthly-average limitation stated."""
from pathlib import Path

import yaml

from app import cards as cards_mod, derived
from app.derived import DERIVED, compute_derived
from app.panels import PANELS
from app.sources import fred
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
CARDS = ("fr10y", "de10y", "fr_de_spread")


def _cfg():
    return cards_mod.load_cards_file(CONFIG / "cards.yaml")


def test_europe_panel_is_bilingual_with_three_cards():
    p = next(p for p in PANELS if p["id"] == "europe")
    assert p["topic"] == "T12" and "/" in p["title"] and "欧洲" in p["title"]
    assert [c["id"] for c in p["charts"]][:3] == list(CARDS)
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    topics = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))
    assert "T12" in topics["topics"] and topics["indicators"]["europe_france"]["topic"] == "T12"


def test_series_use_monthly_oecd_fred_and_env_key_only():
    assert fred.FRED["fred_fr10y"][0] == "IRLTLT01FRM156N"
    assert fred.FRED["fred_de10y"][0] == "IRLTLT01DEM156N"
    assert {"fred_fr10y", "fred_de10y"} <= fred.FULL_HISTORY          # long history for the percentile bands
    assert DERIVED["fr_de_spread_bp"][5] == ["fred_fr10y", "fred_de10y"]
    src = (ROOT / "backend" / "app" / "sources" / "fred.py").read_text(encoding="utf-8")
    assert "FRED_API_KEY" in src


def test_spread_is_france_minus_germany_in_bp():
    base = {"fred_fr10y": [("2026-10-01", 4.9016), ("2026-11-01", 4.8177)],
            "fred_de10y": [("2026-10-01", 3.4159), ("2026-11-01", 3.2955)]}
    out = compute_derived(base, only={"fr_de_spread_bp"})["fr_de_spread_bp"]
    assert [d for d, _ in out] == ["2026-10-01", "2026-11-01"]
    assert out[0][1] == __import__("pytest").approx(148.57, abs=0.01)
    assert out[1][1] == __import__("pytest").approx(152.22, abs=0.01)


def test_cards_attribute_shanghao_observed_levels_and_tbd_alert():
    api = cards_mod.prepare(_cfg(), load_videos(CONFIG / "videos.csv"))
    sp = api["cards"]["fr_de_spread"]
    assert "Shanghao" in sp["attribution"] and "Not Shanghao" not in sp["attribution"]
    observed = [t for t in sp["thresholds"] if t["value"] is not None]
    assert {t["value"] for t in observed} == {80, 139, 168}
    assert all("observation, not a rule" in t["name"] for t in observed)
    assert any(t["value"] is None for t in sp["thresholds"])
    assert "Q25" in api["open_questions"] and api["open_questions"]["Q25"]["status"] == "open"
    for cid in CARDS:
        c = api["cards"][cid]
        assert "monthly" in c["measures"].lower(), cid
        assert c["citations"] and all(not ct.get("other_creator") for ct in c["citations"])
    assert "daily peak" in sp["measures"]
    assert any(ct.get("url") for ct in sp["citations"] if ct.get("external"))
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"] in ("fr_de_spread_bp", "fred_fr10y", "fred_de10y")]   # alert TBD


def test_europe_cards_validate_against_panels():
    ids = {c["id"] for p in PANELS for c in p["charts"]}
    errs = cards_mod.validate(_cfg(), ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set())
    assert errs == []
