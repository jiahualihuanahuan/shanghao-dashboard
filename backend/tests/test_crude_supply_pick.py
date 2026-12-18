"""Shepherd M2 (Not Shanghao): US crude days of supply tab (T23, US EIA weekly)."""
from pathlib import Path
import pytest
import yaml
from app import cards as cards_mod
from app.derived import DERIVED, compute_derived
from app.panels import PANELS
from app.sources import eia
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ("us_crude_days", "us_crude_stocks", "us_spr_stocks", "us_refinery_inputs")


def test_eia_html_parser_and_days_supply_calc():
    sample = """<table><tr>
      <td class='B6'>&nbsp;&nbsp;2026-Dec</td>
      <td class='B5'>12/04&nbsp;</td><td class='B3'>424,555&nbsp;</td>
      <td class='B5'>12/11&nbsp;</td><td class='B3'>422,481&nbsp;</td>
    </tr></table>"""
    pts = eia.parse_leaf_html(sample, scale=1e-3)
    assert pts == [("2026-12-04", pytest.approx(424.555)), ("2026-12-11", pytest.approx(422.481))]
    out = compute_derived({
        "eia_crude_commercial": [("2026-12-11", 422.481)],
        "eia_crude_spr": [("2026-12-11", 263.108)],
        "eia_refinery_inputs": [("2026-12-11", 17.17)],
    }, only={"us_crude_days_commercial", "us_crude_days_total"})
    assert out["us_crude_days_commercial"][0][1] == pytest.approx(422.481 / 17.17)
    assert out["us_crude_days_total"][0][1] == pytest.approx((422.481 + 263.108) / 17.17)


def test_panel_attribution_and_cards_valid():
    p = next(p for p in PANELS if p["id"] == "us_crude_supply")
    assert p["topic"] == "T23"
    assert [c["id"] for c in p["charts"]] == list(NEW)
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    ids = {c["id"] for q in PANELS for c in q["charts"]}
    assert cards_mod.validate(cfg, ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set()) == []
    for cid in NEW:
        assert "Not Shanghao" in cfg["cards"][cid]["attribution"]
        assert any("TBD" in tr["name"] for tr in cfg["cards"][cid]["thresholds"])
    assert cfg["open_questions"]["Q52"]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"].startswith("eia_") or r["metric"].startswith("us_crude_days")]
    doc = (ROOT / "docs/core-us-crude-supply.md").read_text(encoding="utf-8")
    assert "Q52" in doc and "Not Shanghao" in doc
