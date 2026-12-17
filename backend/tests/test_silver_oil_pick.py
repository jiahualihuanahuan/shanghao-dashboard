"""ClearValue Round 5, C6: Silver & oil as crash / inflation hedges tab (T18) - silver price,
gold/oil ratio, silver & gold vs S&P 500 and Brent vs S&P 500 rolling 60-day return correlations.
Source: ClearValue (NOT Shanghao).

Checks: gold/oil ratio formula (same-date/forward-fill alignment, zero denominator skipped), return-to-return
rolling correlation (pct_b) gives +1 / -1 for perfectly co-moving / opposite % returns and leaves the earlier
pct_a-only behaviour unchanged, derived registration on the existing Yahoo series, bilingual T18 panel,
complement to T11 (no duplicate gold/silver ratio) , cards labelled 'ClearValue · not Shanghao' with exact
ClearValue file names + timestamps, Shanghao context citations with video links, no alert rules, open questions
Q40-Q42, core doc."""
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
CARDS = ("silver_price", "gold_oil_ratio", "silver_spx_corr", "oil_spx_corr")
FS = "Why I’m Investing in Silver Now \u2014 Before the Price Surges.srt (ClearValue)"
FO = "Why I'm Investing in Oil \u2014 To Protect Against a Stock Market Crash.srt (ClearValue)"
FG = "Gold Prices\uff1a Why I Believe They're Going Much Higher.srt (ClearValue)"


def _cfg():
    return cards_mod.load_cards_file(CONFIG / "cards.yaml")


def _days(vals, start=1):
    return [(f"2026-01-{start + i:02d}" if start + i <= 31 else f"2026-02-{start + i - 31:02d}", v)
            for i, v in enumerate(vals)]


def test_gold_oil_ratio_divides_gold_by_brent():
    out = compute_derived({"yh_gold": [("2026-12-15", 3738.1), ("2026-12-16", 3638.8)],
                           "yh_brent": [("2026-12-15", 83.17), ("2026-12-16", 86.18), ("2026-12-17", 0.0)]},
                          only={"gold_oil_ratio"})
    got = dict(out["gold_oil_ratio"])
    assert got["2026-12-16"] == pytest.approx(3638.8 / 86.18)
    assert "2026-12-17" not in got            # zero denominator skipped, never inf
    assert DERIVED["gold_oil_ratio"][5] == ["yh_gold", "yh_brent"]


def test_pct_b_compares_returns_not_absolute_changes():
    rets = [0.01, -0.02, 0.015, 0.0, -0.005, 0.03, -0.01, 0.02]
    a, b_same, b_opp = [100.0], [50.0], [50.0]
    for r in rets:
        a.append(a[-1] * (1 + r))
        b_same.append(b_same[-1] * (1 + r))
        b_opp.append(b_opp[-1] * (1 - r))
    same = rolling_corr(_days(a), _days(b_same), window=len(rets), pct_a=True, pct_b=True)
    opp = rolling_corr(_days(a), _days(b_opp), window=len(rets), pct_a=True, pct_b=True)
    assert same[-1][1] == pytest.approx(1.0)
    assert opp[-1][1] == pytest.approx(-1.0)


def test_pct_b_default_false_keeps_existing_behaviour():
    """Default pct_b=False must equal the explicit pct_b=False, and pct_b=True must give a different result
    when b is a price whose level varies, so earlier cards (stock-bond, Brent/10Y) stay unchanged."""
    a = _days([10.0, 11.0, 10.5, 12.0, 11.5, 13.0, 12.2, 12.9])
    b = _days([4.0, 4.2, 4.1, 4.5, 4.4, 4.6, 4.3, 4.7])
    base = rolling_corr(a, b, window=4)
    assert base == rolling_corr(a, b, window=4, pct_b=False)
    assert base != rolling_corr(a, b, window=4, pct_b=True)
    # sign_b still applies with pct_b=True: flipping b's sign flips the correlation.
    pos = rolling_corr(a, b, window=4, pct_a=True, pct_b=True)
    neg = rolling_corr(a, b, window=4, pct_a=True, pct_b=True, sign_b=-1.0)
    assert [d for d, _ in pos] == [d for d, _ in neg]
    assert all(p == pytest.approx(-n) for (_, p), (_, n) in zip(pos, neg))
    # Earlier derived cards still correlate b by absolute change (no pct_b argument).
    import inspect
    for sid in ("stock_bond_corr60", "brent_us10y_corr60", "gold_real10y_corr60"):
        assert "pct_b" not in inspect.getsource(DERIVED[sid][6]), sid


def test_derived_registered_on_existing_yahoo_series():
    assert DERIVED["silver_spx_corr60"][5] == ["yh_silver", "yh_spx"]
    assert DERIVED["gold_spx_corr60"][5] == ["yh_gold", "yh_spx"]
    assert DERIVED["oil_spx_corr60"][5] == ["yh_brent", "yh_spx"]
    for sid in ("gold_oil_ratio", "silver_spx_corr60", "gold_spx_corr60", "oil_spx_corr60"):
        assert DERIVED[sid][3] <= 5
    n = 80
    spx = [6000.0 * (1 + 0.01 * ((i * 7) % 5 - 2)) ** 1 for i in range(n)]
    base = {"yh_spx": _days(spx), "yh_silver": _days([40 * (1 + 0.005 * ((i * 3) % 4 - 1)) for i in range(n)]),
            "yh_gold": _days([3600.0 + i for i in range(n)]), "yh_brent": _days([80.0 + (i % 6) for i in range(n)])}
    out = compute_derived(base, only={"silver_spx_corr60", "gold_spx_corr60", "oil_spx_corr60"})
    for sid in ("silver_spx_corr60", "gold_spx_corr60", "oil_spx_corr60"):
        assert out[sid] and all(-1.0 <= v <= 1.0 for _, v in out[sid])


def test_t18_panel_is_bilingual_and_complements_t11():
    p = next(p for p in PANELS if p["id"] == "silver_oil")
    assert p["topic"] == "T18" and "\u767d\u94f6\u4e0e\u539f\u6cb9" in p["title"]
    assert [c["id"] for c in p["charts"]] == list(CARDS)
    assert p["charts"][0]["series"] == ["yh_silver"]
    assert p["charts"][2]["series"] == ["silver_spx_corr60", "gold_spx_corr60"]
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    gold = next(q for q in PANELS if q["id"] == "gold")
    assert "silver_price" not in [c["id"] for c in gold["charts"]]
    t18_series = {s for c in p["charts"] for s in c["series"]}
    assert "gold_silver_ratio" not in t18_series and "brent_us10y_corr60" not in t18_series
    ind = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))
    assert "T18" in ind["topics"] and ind["indicators"]["silver_oil_hedges"]["topic"] == "T18"
    ids = [c["id"] for q in PANELS for c in q["charts"]]
    assert len(ids) == len(set(ids))


def test_cards_attribute_clearvalue_with_exact_files_and_times():
    cfg = _cfg()
    api = cards_mod.prepare(cfg, load_videos(CONFIG / "videos.csv"))
    for cid in CARDS:
        c = api["cards"][cid]
        assert "ClearValue" in c["attribution"] and "Not Shanghao" in c["attribution"], cid
    cv = [ct for cid in CARDS for ct in api["cards"][cid]["citations"] if ct.get("other_creator")]
    for ct in cv:
        assert ct["creator"] == "ClearValue" and ct["file"] in (FS, FO, FG)
    got = {(ct["file"], ct["at"]) for ct in cv}
    for key in ((FS, "00:00:47"), (FS, "00:13:53"), (FS, "00:16:32"), (FS, "00:16:56"),
                (FO, "00:10:32"), (FO, "00:11:45"), (FG, "00:01:44")):
        assert key in got, key
    sh = [ct for cid in CARDS for ct in api["cards"][cid]["citations"] if not ct.get("external")]
    assert sh and {ct["date"] for ct in sh} == {"2026-02-03", "2026-03-24"}
    assert all(ct.get("url", "").startswith("https://youtu.be/") for ct in sh)


def test_cad_note_and_observations_are_not_alerts():
    cfg = _cfg()
    text = " ".join(str(cfg["cards"][cid].get(k, "")) for cid in CARDS for k in ("attribution", "how_to_read"))
    assert "Canadian" in text and "CAD/USD" in text
    hit = [t for t in cfg["cards"]["silver_price"]["thresholds"] if t["value"] == 50]
    assert len(hit) == 1 and hit[0]["not_his"] is True and "op" not in hit[0]
    for cid in CARDS:
        assert any(t["value"] is None for t in cfg["cards"][cid]["thresholds"]), cid
        for t in cfg["cards"][cid]["thresholds"]:
            assert "op" not in t, cid


def test_no_alert_rules_and_questions_q40_q42_open():
    cfg = _cfg()
    assert set(cfg["cards"]["silver_price"]["open_questions"]) == {"Q40", "Q42"}
    assert set(cfg["cards"]["gold_oil_ratio"]["open_questions"]) == {"Q41", "Q42"}
    assert set(cfg["cards"]["oil_spx_corr"]["open_questions"]) == {"Q41", "Q42"}
    for q in ("Q40", "Q41", "Q42"):
        assert cfg["open_questions"][q]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    new = {"yh_silver", "gold_oil_ratio", "silver_spx_corr60", "gold_spx_corr60", "oil_spx_corr60"}
    assert not [r for r in rules if r["metric"] in new]


def test_cards_validate_against_panels():
    ids = {c["id"] for p in PANELS for c in p["charts"]}
    errs = cards_mod.validate(_cfg(), ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set())
    assert errs == []


def test_core_doc_names_clearvalue_and_links_readme():
    spec = importlib.util.spec_from_file_location("gen_core_docs", ROOT / "tools" / "gen_core_docs.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.main(check=True) == 0
    doc = (ROOT / "docs" / "core-silver-oil-hedges.md").read_text(encoding="utf-8")
    assert "ClearValue, NOT Shanghao" in doc and "second creator" not in doc
    assert "youtu.be/18mK6OEutyc" in doc and "youtu.be/3l5m7wleIjA" in doc
    assert "docs/core-silver-oil-hedges.md" in (ROOT / "README.md").read_text(encoding="utf-8")
