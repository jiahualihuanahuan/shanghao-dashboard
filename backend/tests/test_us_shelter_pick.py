"""Shanghao S8: US shelter & rent inflation supplement on Fed & labor tab (T3)."""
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
NEW = ("us_shelter_yoy", "us_rent_oer_yoy")


def test_fred_series_and_yoy_calc():
    assert fred.FRED["fred_cpi_shelter"][0] == "CUSR0000SAH1"
    assert fred.FRED["fred_cpi_rent"][0] == "CUSR0000SEHA"
    assert fred.FRED["fred_cpi_oer"][0] == "CUSR0000SEHC"
    for sid in ("fred_cpi_shelter", "fred_cpi_rent", "fred_cpi_oer"):
        assert sid in fred.FULL_HISTORY
    assert DERIVED["cpi_shelter_yoy"][5] == ["fred_cpi_shelter"]
    out = compute_derived({
        "fred_cpi_shelter": [("2025-11-01", 400.0), ("2026-11-01", 416.0)],
    }, only={"cpi_shelter_yoy"})["cpi_shelter_yoy"]
    assert out == [("2026-11-01", pytest.approx(4.0))]


def test_appended_to_fed_tab_and_cards_valid():
    p = next(p for p in PANELS if p["id"] == "fed")
    assert p["topic"] == "T3"
    assert [c["id"] for c in p["charts"][-2:]] == list(NEW)
    for c in p["charts"][-2:]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []
    for cid in NEW:
        assert any("TBD" in tr["name"] for tr in cfg["cards"][cid]["thresholds"])
    assert cfg["open_questions"]["Q50"]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"] in {"cpi_shelter_yoy", "cpi_rent_yoy", "cpi_oer_yoy"}]
    doc = (ROOT / "docs/core-us-shelter-rent.md").read_text(encoding="utf-8")
    assert "Q50" in doc
