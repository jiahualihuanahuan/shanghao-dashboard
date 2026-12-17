"""Daily concept pick 2026-12-17: Stocks vs bonds tab (T13), the 60/40 diversification check from ClearValue (NOT Shanghao).

Checks: sign_b flips the bond-yield change into a bond-price proxy, stock_bond_corr60 registration and sign,
bilingual T13 panel, cards labelled 'ClearValue · Not Shanghao' with video title + timestamp, Shanghao context
citations kept separate, zero only as a reference marker, alert TBD + open questions Q26/Q27, and the generated
core doc naming ClearValue while the Shepherd docs keep 'second creator'."""
import importlib.util
from pathlib import Path

import pytest
import yaml

from app import cards as cards_mod
from app.derived import DERIVED, compute_derived, rolling_corr
from app.panels import PANELS
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
CARDS = ("stock_bond_corr", "sb_spx", "sb_us10y")


def _cfg():
    return cards_mod.load_cards_file(CONFIG / "cards.yaml")


def _dates(n):
    return [f"2026-{1 + i // 28:02d}-{1 + i % 28:02d}" for i in range(n)]


def test_sign_b_flips_correlation_and_default_is_unchanged():
    n = 70
    d = _dates(n)
    spx, y = [(d[0], 100.0)], [(d[0], 4.0)]
    for i in range(1, n):
        r = 0.01 * ((i * 7) % 5 - 2) + 0.0013 * ((i * 3) % 4)          # varying daily returns
        spx.append((d[i], spx[-1][1] * (1 + r)))
        y.append((d[i], y[-1][1] - r * 10))                        # yield falls when stocks rise
    base = rolling_corr(spx, y, pct_a=True)
    flipped = rolling_corr(spx, y, pct_a=True, sign_b=-1.0)
    assert base and len(base) == len(flipped)
    for (_, a), (_, b) in zip(base, flipped):
        assert b == pytest.approx(-a, abs=1e-12)
    assert all(v == pytest.approx(-1.0, abs=1e-4) for _, v in base)    # yield-change view: stocks up <-> yields down
    assert all(v == pytest.approx(1.0, abs=1e-4) for _, v in flipped)    # bond-price view: sign flips (yield down = bond up)
    assert rolling_corr(spx, y, pct_a=True, sign_b=1.0) == base


def test_stock_bond_corr60_registered_with_bond_price_sign():
    assert DERIVED["stock_bond_corr60"][5] == ["yh_spx", "yh_tnx", "ust_10y"]
    n = 70
    d = _dates(n)
    spx, tnx = [(d[0], 100.0)], [(d[0], 4.0)]
    for i in range(1, n):
        r = 0.01 * ((i * 5) % 7 - 3) + 0.002 * (i % 2)
        spx.append((d[i], spx[-1][1] * (1 + r)))
        tnx.append((d[i], tnx[-1][1] + r * 8))      # stocks and yields move together => stocks and bond PRICES opposite
    out = compute_derived({"yh_spx": spx, "yh_tnx": tnx}, only={"stock_bond_corr60"})["stock_bond_corr60"]
    assert out and all(v == pytest.approx(-1.0, abs=1e-9) for _, v in out)
    # falls back to the Treasury 10Y when Yahoo is missing
    out2 = compute_derived({"yh_spx": spx, "ust_10y": tnx}, only={"stock_bond_corr60"})["stock_bond_corr60"]
    assert out2 == out


def test_t13_panel_is_bilingual_with_three_cards():
    p = next(p for p in PANELS if p["id"] == "stock_bond")
    assert p["topic"] == "T13" and "/" in p["title"] and "股债" in p["title"]
    assert [c["id"] for c in p["charts"]] == list(CARDS)
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    ind = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))
    assert "T13" in ind["topics"] and ind["indicators"]["stock_bond"]["topic"] == "T13"
    ids = [c["id"] for q in PANELS for c in q["charts"]]
    assert len(ids) == len(set(ids))                                   # chart ids stay unique


def test_cards_attribute_clearvalue_and_keep_shanghao_context_separate():
    videos = load_videos(CONFIG / "videos.csv")
    cfg = _cfg()
    api = cards_mod.prepare(cfg, videos)
    for cid in CARDS:
        c = api["cards"][cid]
        assert "ClearValue" in c["attribution"] and "Not Shanghao" in c["attribution"], cid
    cv = [ct for cid in CARDS for ct in api["cards"][cid]["citations"] if ct.get("other_creator")]
    assert len(cv) == 3
    for ct in cv:
        assert ct["creator"] == "ClearValue" and "60" in ct["file"] and ct["at"].startswith("00:0")
    sh = [ct for cid in CARDS for ct in api["cards"][cid]["citations"] if not ct.get("external")]
    assert {ct["date"] for ct in sh} == {"2025-01-14", "2026-03-24"}
    assert all(ct.get("url", "").startswith("https://youtu.be/") for ct in sh)
    urls = {ct.get("url") for ct in api["cards"]["stock_bond_corr"]["citations"] if ct.get("external") and ct.get("url")}
    assert any("bis.org" in u for u in urls) and any("federalreserve.gov" in u for u in urls)
    # Shepherd's citations are untouched: no creator field, so they keep the 'other creator, not Shanghao' label
    shepherd = [ct for c in cfg["cards"].values() for ct in c.get("citations") or []
                if ct.get("other_creator") and not ct.get("creator")]
    assert shepherd


def test_zero_is_reference_only_alert_tbd_and_questions_open():
    cfg = _cfg()
    thr = cfg["cards"]["stock_bond_corr"]["thresholds"]
    zero = [t for t in thr if t["value"] == 0]
    assert len(zero) == 1 and zero[0]["not_his"] is True and "op" not in zero[0]
    assert any(t["value"] is None for t in thr)
    assert {"Q26", "Q27"} <= set(cfg["cards"]["stock_bond_corr"]["open_questions"])
    assert cfg["open_questions"]["Q26"]["status"] == "open" and cfg["open_questions"]["Q27"]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"] == "stock_bond_corr60"]


def test_cards_validate_against_panels():
    ids = {c["id"] for p in PANELS for c in p["charts"]}
    errs = cards_mod.validate(_cfg(), ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set())
    assert errs == []


def test_core_doc_names_clearvalue_and_shepherd_docs_unchanged():
    spec = importlib.util.spec_from_file_location("gen_core_docs", ROOT / "tools" / "gen_core_docs.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.main(check=True) == 0
    doc = (ROOT / "docs" / "core-stock-bond.md").read_text(encoding="utf-8")
    assert "ClearValue, NOT Shanghao" in doc and "second creator" not in doc and "youtu.be/" in doc
    gold = (ROOT / "docs" / "core-gold-real-rates.md").read_text(encoding="utf-8")
    assert "second creator, NOT Shanghao" in gold
