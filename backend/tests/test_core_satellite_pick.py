"""Tests for T33 core-satellite portfolios & weight drift (Shepherd Capital Markets, Not Shanghao; 2026-12-27)."""
import copy
import re
from pathlib import Path

import pytest
import yaml

from app import core_satellite as cs
from app.derived import DERIVED, compute_derived, deps_for
from app.panels import PANELS
from app.sources import yahoo

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ["cs_performance", "cs_weights", "cs_drawdown"]
FILE = "核心卫星组合：一个能帮你“活下去”的核心投资概念.srt"


def _yaml(name):
    return yaml.safe_load((CONFIG / name).read_text(encoding="utf-8"))


def _cfg():
    return copy.deepcopy(_yaml("indicators.yaml")["core_satellite"])


def _raw():
    # 2025-12-24 is exactly 365 days before 2026-12-24.
    d = ["2025-12-24", "2026-06-01", "2026-12-24"]
    return {
        "yh_spy": list(zip(d, [100.0, 110.0, 100.0])),
        "yh_nvda": list(zip(d, [100.0, 200.0, 150.0])),
        "yh_tsla": list(zip(d, [100.0, 50.0, 100.0])),
        "yh_soxx": list(zip(d, [100.0, 100.0, 50.0])),
    }


def test_sources_and_illustrative_config():
    assert [yahoo.SYMBOLS[k][0] for k in ("yh_spy", "yh_nvda", "yh_tsla", "yh_soxx")] == ["SPY", "NVDA", "TSLA", "SOXX"]
    cfg = _cfg()
    assert cfg["mode"] == "buy_and_hold"
    holdings = [cfg["core"]] + cfg["satellites"]
    assert [h["weight"] for h in holdings] == [70, 10, 10, 10]
    assert [(h["lower"], h["upper"]) for h in holdings] == [(65, 75), (7, 13), (7, 13), (7, 13)]
    assert deps_for("cs_portfolio") == ["yh_spy", "yh_nvda", "yh_tsla", "yh_soxx"]
    assert "illustrative" in (CONFIG / "indicators.yaml").read_text(encoding="utf-8").lower()


def test_weight_drift_performance_and_drawdown_math():
    out = compute_derived(_raw(), only=set(cs.OUTPUTS))
    # Day 2 holdings: 77, 20, 5, 10 = 112. Day 3: 70, 15, 10, 5 = 100.
    assert [v for _, v in out["cs_portfolio"]] == pytest.approx([100, 112, 100])
    assert [v for _, v in out["cs_concentrated"]] == pytest.approx([100, 350 / 3, 100])
    assert [v for _, v in out["cs_core_only"]] == pytest.approx([100, 110, 100])
    expected = {
        "cs_weight_core": [70, 77 / 112 * 100, 70],
        "cs_weight_sat1": [10, 20 / 112 * 100, 15],
        "cs_weight_sat2": [10, 5 / 112 * 100, 10],
        "cs_weight_sat3": [10, 10 / 112 * 100, 5],
    }
    for key, vals in expected.items():
        assert [v for _, v in out[key]] == pytest.approx(vals)
    for i in range(3):
        assert sum(out[k][i][1] for k in cs.WEIGHT_OUTPUTS) == pytest.approx(100)
    assert [v for _, v in out["cs_portfolio_dd"]] == pytest.approx([0, 0, (100 / 112 - 1) * 100])
    assert out["cs_core_only_dd"][-1][1] == pytest.approx((100 / 110 - 1) * 100)


def test_alignment_window_and_missing_data():
    raw = _raw()
    raw["yh_spy"].insert(0, ("2025-12-01", 90.0))
    raw["yh_nvda"].insert(2, ("2026-07-01", 999.0))   # date not shared by the other holdings
    out = cs.simulate(raw, _cfg())
    assert [d for d, _ in out["cs_portfolio"]] == ["2025-12-24", "2026-06-01", "2026-12-24"]

    missing = _raw()
    del missing["yh_tsla"]
    assert DERIVED["cs_portfolio"][6](missing) == []

    short = {k: v[1:] for k, v in _raw().items()}
    assert cs.simulate(short, _cfg())["cs_portfolio"] == []

    bad = _raw()
    bad["yh_soxx"][1] = ("2026-06-01", 0.0)
    with pytest.raises(ValueError, match="invalid price"):
        cs.simulate(bad, _cfg())


def test_config_changes_weights_and_invalid_config_fails(tmp_path):
    cfg = _cfg()
    cfg["core"]["weight"] = 65
    cfg["satellites"][0]["weight"] = 15
    cfg["satellites"][0]["upper"] = 15
    out = cs.simulate(_raw(), cfg)
    assert out["cs_weight_core"][0][1] == pytest.approx(65)
    assert out["cs_weight_sat1"][0][1] == pytest.approx(15)

    bad = _cfg()
    bad["core"]["weight"] = 71
    with pytest.raises(cs.ConfigError, match="sum to 100"):
        cs.validate(bad)
    undecided = _cfg()
    undecided["mode"] = None
    with pytest.raises(cs.ConfigError, match="Q78"):
        cs.validate(undecided)

    # A Service-specific config directory is honoured.
    (tmp_path / "indicators.yaml").write_text(yaml.safe_dump({"core_satellite": cfg}), encoding="utf-8")
    custom = compute_derived(_raw(), only={"cs_weight_core"}, config_dir=tmp_path)
    assert custom["cs_weight_core"][0][1] == pytest.approx(65)


def test_stdlib_fallback_matches_yaml():
    text = (CONFIG / "indicators.yaml").read_text(encoding="utf-8")
    assert cs._parse_stdlib(text)["core_satellite"] == _cfg()


def test_panel_and_cards_attribution():
    panels = [p for p in PANELS if p["topic"] == "T33"]
    assert len(panels) == 1 and panels[0]["id"] == "core_satellite"
    assert "Not Shanghao" in panels[0]["title"]
    charts = panels[0]["charts"]
    assert [c["id"] for c in charts] == NEW
    assert charts[0]["series"] == ["cs_portfolio", "cs_concentrated", "cs_core_only"]
    assert charts[1]["series"] == cs.WEIGHT_OUTPUTS
    assert charts[2]["series"] == ["cs_portfolio_dd", "cs_concentrated_dd", "cs_core_only_dd"]
    for c in charts:
        assert c["indicator"] == "core_satellite"
        assert any("一" <= ch <= "鿿" for ch in c["title"])

    cfg = _yaml("cards.yaml")
    for cid in NEW:
        card = cfg["cards"][cid]
        assert "Shepherd Capital Markets" in card["attribution"] and "Not Shanghao" in card["attribution"]
        assert "not Canadian" in card["attribution"]
        assert card["how_to_read"] and card["how_to_read_zh"]
        transcript = [c for c in card["citations"] if "url" not in c]
        assert transcript
        for c in card["citations"]:
            assert c.get("external") is True
            assert "市场概述" not in c["file"]
        for c in transcript:
            assert c["other_creator"] is True and c["file"] == FILE
        assert any("vanguard.com" in c.get("url", "") for c in card["citations"])
        assert any(t["value"] is None for t in card["thresholds"])
        for t in card["thresholds"]:
            if t["value"] is not None:
                assert cid == "cs_weights" and t["value"] in (65, 75, 7, 13)
                assert "Shepherd" in t["note"]
    assert cfg["cards"]["cs_performance"]["open_questions"] == ["Q77", "Q78"]
    assert cfg["cards"]["cs_weights"]["open_questions"] == ["Q77", "Q78"]
    assert cfg["cards"]["cs_drawdown"]["open_questions"] == ["Q77"]
    for q in ("Q77", "Q78"):
        assert cfg["open_questions"][q]["status"] == "open"
        assert "T33" in cfg["open_questions"][q]["question"]

    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"] in set(cs.OUTPUTS) | {"yh_tsla", "yh_soxx"}]


def test_indicator_keywords():
    ind = _yaml("indicators.yaml")
    assert "Not Shanghao" in ind["topics"]["T33"]
    entry = ind["indicators"]["core_satellite"]
    assert entry["topic"] == "T33"
    for kw in entry["keywords"]:
        assert not any(ord(ch) < 32 for ch in kw), repr(kw)
        re.compile(kw, re.I)
    boundary = chr(92) + "b"
    assert boundary + "SOXX" + boundary in entry["keywords"]
    assert any(re.search(k, "核心卫星组合", re.I) for k in entry["keywords"])


def test_generated_doc_and_links():
    doc = (ROOT / "docs" / "core-core-satellite.md").read_text(encoding="utf-8")
    assert "NOT Shanghao" in doc and "Q77" in doc and "Q78" in doc and "T33" in doc
    assert FILE in doc and "市场概述" not in doc
    assert "docs/core-core-satellite.md" in (ROOT / "README.md").read_text(encoding="utf-8")
    assert "| T33 |" in (ROOT / "docs" / "reference.md").read_text(encoding="utf-8")
