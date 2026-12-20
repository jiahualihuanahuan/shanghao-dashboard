"""Daily pick 2026-12-20 (Shanghao): Europe fiscal spillover — BTP-Bund spread, EUR/USD & Europe vs US RS (T12)."""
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
NEW = ("it_de_spread", "eurusd", "eu_us_rs")


def test_series_and_derived_calcs():
    assert fred.FRED["fred_it10y"][0] == "IRLTLT01ITM156N"
    assert "fred_it10y" in fred.FULL_HISTORY
    assert yahoo.SYMBOLS["yh_eurusd"][0] == "EURUSD=X"
    assert yahoo.SYMBOLS["yh_fez"][0] == "FEZ"
    assert yahoo.SYMBOLS["yh_ewg"][0] == "EWG"

    assert DERIVED["it_de_spread_bp"][5] == ["fred_it10y", "fred_de10y"]
    assert DERIVED["fez_spy_rs"][5] == ["yh_fez", "yh_spy"]
    assert DERIVED["ewg_spy_rs"][5] == ["yh_ewg", "yh_spy"]

    out = compute_derived({
        "fred_it10y": [("2026-10-01", 4.68)],
        "fred_de10y": [("2026-10-01", 3.42)],
        "yh_fez": [("2026-12-18", 62.10)],
        "yh_ewg": [("2026-12-18", 39.36)],
        "yh_spy": [("2026-12-18", 727.39)],
    }, only={"it_de_spread_bp", "fez_spy_rs", "ewg_spy_rs"})
    assert out["it_de_spread_bp"] == [("2026-10-01", pytest.approx(126.0))]
    assert out["fez_spy_rs"] == [("2026-12-18", pytest.approx(62.10 / 727.39))]
    assert out["ewg_spy_rs"] == [("2026-12-18", pytest.approx(39.36 / 727.39))]


def test_t12_panel_cards_citations_and_no_invented_alerts():
    p = next(p for p in PANELS if p["id"] == "europe")
    assert p["topic"] == "T12"
    assert any("\u4e00" <= ch <= "\u9fff" for ch in p["title"])
    chart_ids = [c["id"] for c in p["charts"]]
    assert chart_ids == ["fr10y", "de10y", "fr_de_spread", "it_de_spread", "eurusd", "eu_us_rs"]
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]

    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []

    for cid in NEW:
        card = cfg["cards"][cid]
        assert "Shanghao" in card["attribution"]
        assert "Not Shanghao" not in card["attribution"]
        assert any("TBD" in tr["name"] for tr in card["thresholds"])
        assert any(not cite.get("external") for cite in card["citations"]), cid
        assert any(cite.get("external") and cite.get("url") for cite in card["citations"]), cid

    assert cfg["open_questions"]["Q64"]["status"] == "open"
    assert cfg["open_questions"]["Q65"]["status"] == "open"

    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    new_metrics = {"fred_it10y", "it_de_spread_bp", "yh_eurusd", "yh_fez", "yh_ewg", "fez_spy_rs", "ewg_spy_rs"}
    assert not [r for r in rules if r["metric"] in new_metrics]

    ind = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))["indicators"]["europe_france"]
    assert ind["topic"] == "T12"
    for kw in ind["keywords"]:
        assert not any(ord(ch) < 32 for ch in kw), repr(kw)
        re.compile(kw, re.I)

    doc = (ROOT / "docs/core-europe-france-spread.md").read_text(encoding="utf-8")
    assert "BTP-Bund" in doc and "Q64" in doc and "Q65" in doc
