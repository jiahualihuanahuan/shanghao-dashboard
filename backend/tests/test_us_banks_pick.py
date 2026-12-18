"""Shanghao S7: US banks & financials tab (T21)."""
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
NEW = ("us_xlf", "us_kre", "kre_xlf_ratio")


def test_yahoo_and_derived_ratio():
    assert yahoo.SYMBOLS["yh_xlf"][0] == "XLF"
    assert yahoo.SYMBOLS["yh_kre"][0] == "KRE"
    assert DERIVED["kre_xlf_ratio"][5] == ["yh_kre", "yh_xlf"]
    out = compute_derived({
        "yh_kre": [("2026-12-16", 60.0), ("2026-12-17", 62.0)],
        "yh_xlf": [("2026-12-16", 50.0), ("2026-12-17", 50.0)],
    }, only={"kre_xlf_ratio"})["kre_xlf_ratio"]
    assert out == [("2026-12-16", pytest.approx(1.2)), ("2026-12-17", pytest.approx(1.24))]


def test_panel_bilingual_and_cards_valid():
    p = next(p for p in PANELS if p["id"] == "us_banks")
    assert p["topic"] == "T21"
    assert [c["id"] for c in p["charts"]] == list(NEW)
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []
    for cid in NEW:
        assert any("TBD" in tr["name"] for tr in cfg["cards"][cid]["thresholds"])
    assert cfg["open_questions"]["Q49"]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"] in {"yh_xlf", "yh_kre", "kre_xlf_ratio"}]
    doc = (ROOT / "docs/core-us-banks.md").read_text(encoding="utf-8")
    assert "Q49" in doc
