"""Shanghao S3: China property & local-debt restructuring tab (T19)."""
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
NEW = ("cn_home_prices", "cn_home_prices_yoy", "cn_private_credit_gdp", "cn_corp_credit_gdp", "cn_hh_credit_gdp")


def test_fred_series_and_derived_yoy():
    for sid, fcode in [
        ("fred_cn_home_prices", "QCNR628BIS"),
        ("fred_cn_private_credit_gdp", "QCNPAM770A"),
        ("fred_cn_corp_credit_gdp", "QCNNAM770A"),
        ("fred_cn_hh_credit_gdp", "QCNHAM770A"),
    ]:
        assert fred.FRED[sid][0] == fcode
        assert sid in fred.FULL_HISTORY
    assert DERIVED["cn_home_prices_yoy"][5] == ["fred_cn_home_prices"]
    base = {"fred_cn_home_prices": [
        ("2025-04-01", 100.0), ("2025-07-01", 98.0), ("2025-10-01", 96.0),
        ("2026-01-01", 92.0), ("2026-04-01", 90.0),
    ]}
    out = compute_derived(base, only={"cn_home_prices_yoy"})["cn_home_prices_yoy"]
    assert out == [("2026-04-01", pytest.approx(-10.0))]


def test_panel_bilingual_and_cards_valid():
    p = next(p for p in PANELS if p["id"] == "china_debt")
    assert p["topic"] == "T19"
    assert [c["id"] for c in p["charts"]] == list(NEW)
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []
    for cid in NEW:
        assert any("TBD" in tr["name"] for tr in cfg["cards"][cid]["thresholds"])
    assert cfg["open_questions"]["Q45"]["status"] == "open"
    assert cfg["open_questions"]["Q46"]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"].startswith("fred_cn_") or r["metric"] == "cn_home_prices_yoy"]
    doc = (ROOT / "docs/core-china-property-debt.md").read_text(encoding="utf-8")
    assert "Q45" in doc and "Q46" in doc
