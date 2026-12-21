"""Tests for T29 Private credit & BDC stress (Shepherd Capital Markets, Not Shanghao; daily pick 2026-12-21)."""
from pathlib import Path
import re
import yaml

from app.derived import DERIVED
from app.panels import PANELS
from app.sources import fred, yahoo

ROOT = Path(__file__).resolve().parents[2]


def test_private_credit_sources_registered():
    for sid in ("yh_bizd", "yh_arcc", "yh_obdc", "yh_hyg", "yh_owl", "yh_bx", "yh_apo", "yh_kkr", "yh_cg"):
        assert sid in yahoo.SYMBOLS, f"{sid} missing from yahoo.SYMBOLS"
    assert "fred_bank_ndfi_loans" in fred.FRED
    assert fred.FRED["fred_bank_ndfi_loans"][0] == "LNFACBM027NBOG"
    assert "fred_bank_ndfi_loans" in fred.FULL_HISTORY


def test_private_credit_derived_math():
    dates = [f"2026-01-{d:02d}" for d in range(1, 6)]
    raw = {
        "yh_bizd": list(zip(dates, [10.0, 12.0, 11.0, 9.0, 9.6])),
        "yh_arcc": list(zip(dates, [20.0, 20.0, 19.0, 18.0, 18.0])),
        "yh_obdc": list(zip(dates, [15.0, 15.0, 12.0, 12.0, 12.0])),
        "yh_hyg":  list(zip(dates, [80.0, 80.0, 80.0, 80.0, 80.0])),
        "yh_spy":  list(zip(dates, [500.0, 500.0, 500.0, 500.0, 500.0])),
        "yh_owl":  list(zip(dates, [20.0, 25.0, 20.0, 15.0, 12.5])),
        "yh_bx":   list(zip(dates, [150.0, 160.0, 140.0, 120.0, 120.0])),
        "yh_apo":  list(zip(dates, [140.0, 140.0, 126.0, 126.0, 126.0])),
        "yh_kkr":  list(zip(dates, [120.0, 120.0, 100.0, 90.0, 90.0])),
        "yh_cg":   list(zip(dates, [60.0, 60.0, 48.0, 42.0, 36.0])),
    }
    out = {k: DERIVED[k][6](raw) for k in DERIVED if k.startswith(('bizd_', 'arcc_', 'obdc_', 'owl_', 'bx_', 'apo_', 'kkr_', 'cg_'))}
    for k in (
        "bizd_drawdown_pct", "arcc_drawdown_pct", "obdc_drawdown_pct",
        "bizd_hyg_rs", "bizd_spy_rs",
        "owl_drawdown_pct", "bx_drawdown_pct", "apo_drawdown_pct", "kkr_drawdown_pct", "cg_drawdown_pct",
    ):
        assert k in DERIVED
        assert len(out[k]) == 5

    assert abs(out["bizd_drawdown_pct"][-1][1] - (-20.0)) < 1e-6
    assert abs(out["owl_drawdown_pct"][-1][1] - (-50.0)) < 1e-6
    assert abs(out["bizd_hyg_rs"][-1][1] - 0.12) < 1e-6
    assert abs(out["bizd_spy_rs"][-1][1] - 0.0192) < 1e-6


def test_private_credit_panel_and_cards():
    t29 = [p for p in PANELS if p["topic"] == "T29"]
    assert len(t29) == 1
    assert t29[0]["id"] == "private_credit"
    assert "Not Shanghao" in t29[0]["title"]
    chart_ids = [c["id"] for c in t29[0]["charts"]]
    assert chart_ids == ["pc_bdc_dd", "pc_bdc_vs_hy", "pc_alt_managers_dd", "us_bank_ndfi_loans"]

    cfg = yaml.safe_load((ROOT / "config" / "cards.yaml").read_text(encoding="utf-8"))
    for cid in chart_ids:
        card = cfg["cards"][cid]
        assert "Not Shanghao" in card["attribution"]
        assert "Shepherd" in card["attribution"]
        assert card["citations"], f"{cid} missing citations"
        for cite in card["citations"]:
            assert cite.get("other_creator") is True
            assert cite.get("external") is True
        for th in card["thresholds"]:
            if th["value"] is not None:
                assert th.get("not_his") is True

    for q in ("Q66", "Q67"):
        assert cfg["open_questions"][q]["status"] == "open"


def test_private_credit_indicator_keywords_valid_regex():
    ind = yaml.safe_load((ROOT / "config" / "indicators.yaml").read_text(encoding="utf-8"))
    entry = ind["indicators"]["private_credit"]
    assert entry["topic"] == "T29"
    for kw in entry["keywords"]:
        assert "\x08" not in kw
        re.compile(kw)
    assert r"\bBDC\b" in entry["keywords"]
