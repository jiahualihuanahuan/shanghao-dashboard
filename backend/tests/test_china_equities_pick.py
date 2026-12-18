"""Shanghao S4 & S5: Hong Kong, China ADRs & A-shares / National Team tab (T20)."""
from pathlib import Path
import yaml
from app import cards as cards_mod
from app.panels import PANELS
from app.sources import yahoo
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ("hk_hsi", "hk_tech", "cn_kweb", "cn_ssec", "cn_csi300_etf", "cn_ashr")


def test_yahoo_symbols_registered():
    for sid, sym in [
        ("yh_hsi", "^HSI"), ("yh_hstech", "3033.HK"), ("yh_kweb", "KWEB"),
        ("yh_ssec", "000001.SS"), ("yh_csi300_etf", "510300.SS"), ("yh_ashr", "ASHR"),
    ]:
        assert yahoo.SYMBOLS[sid][0] == sym


def test_panel_bilingual_and_cards_valid():
    p = next(p for p in PANELS if p["id"] == "china_equities")
    assert p["topic"] == "T20"
    assert [c["id"] for c in p["charts"]] == list(NEW)
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []
    for cid in NEW:
        assert any("TBD" in tr["name"] for tr in cfg["cards"][cid]["thresholds"])
    assert cfg["open_questions"]["Q47"]["status"] == "open"
    assert cfg["open_questions"]["Q48"]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"] in {"yh_hsi", "yh_hstech", "yh_kweb", "yh_ssec", "yh_csi300_etf", "yh_ashr"}]
    doc = (ROOT / "docs/core-china-equities.md").read_text(encoding="utf-8")
    assert "Q47" in doc and "Q48" in doc
