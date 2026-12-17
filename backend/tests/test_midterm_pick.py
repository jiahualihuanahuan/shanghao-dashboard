"""ClearValue Round 4, C5: Midterm-year S&P 500 pattern tab (T17) - S&P 500 level, calendar-year YTD return,
drawdown from the calendar-year running peak. Source: ClearValue (NOT Shanghao).

Checks: YTD and YTD-drawdown formulas (base = previous year-end close; years whose base is outside the history are
skipped), derived registration on Yahoo ^GSPC with a daily stale window, bilingual T17 panel flagged as US equity
seasonality, cards labelled 'ClearValue · not Shanghao' with exact ClearValue file names + timestamps, Shanghao context
citations with video links, cited averages only as observations, no alert rules, open questions Q37-Q39, core doc."""
import importlib.util
from pathlib import Path

import pytest
import yaml

from app import cards as cards_mod
from app.derived import DERIVED, compute_derived, ytd_drawdown_pct, ytd_pct
from app.panels import PANELS
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
CARDS = ("spx_midterm_level", "spx_midterm_ytd", "spx_midterm_drawdown")
F1 = "The Stock Market's Midterm Election Pattern： 98 Years of Data.srt (ClearValue)"
F2 = "Stocks Have Done THIS After Every Midterm Election Since 1950.srt (ClearValue)"

# Real Yahoo ^GSPC closes used for the live check (previous year-end, 2026 peak, latest).
LIVE = [("2025-12-17", 6721.43), ("2025-12-30", 6896.24), ("2025-12-31", 6845.50),
        ("2026-01-02", 6858.47), ("2026-03-30", 6343.72), ("2026-10-06", 7818.93),
        ("2026-12-15", 6890.0), ("2026-12-16", 6974.08)]


def _cfg():
    return cards_mod.load_cards_file(CONFIG / "cards.yaml")


def test_ytd_pct_uses_previous_year_end_close():
    got = dict(ytd_pct(LIVE))
    assert got["2026-12-16"] == pytest.approx((6974.08 / 6845.50 - 1) * 100)
    assert got["2026-01-02"] == pytest.approx((6858.47 / 6845.50 - 1) * 100)
    assert got["2026-03-30"] == pytest.approx((6343.72 / 6845.50 - 1) * 100)
    # 2025 dates have no 2024 year-end close in the history -> skipped, not guessed
    assert not [d for d in got if d.startswith("2025")]


def test_ytd_drawdown_from_running_peak_including_year_end_base():
    got = dict(ytd_drawdown_pct(LIVE))
    assert got["2026-12-16"] == pytest.approx((6974.08 / 7818.93 - 1) * 100)
    assert got["2026-10-06"] == pytest.approx(0.0)
    assert got["2026-03-30"] == pytest.approx((6343.72 / 6858.47 - 1) * 100)
    assert all(v <= 0 for v in got.values())
    assert not [d for d in got if d.startswith("2025")]


def test_drawdown_counts_fall_straight_from_start_of_year():
    s = [("2025-12-31", 100.0), ("2026-01-02", 95.0), ("2026-01-05", 97.0)]
    got = dict(ytd_drawdown_pct(s))
    assert got["2026-01-02"] == pytest.approx(-5.0)       # peak = previous year-end close
    assert got["2026-01-05"] == pytest.approx(-3.0)


def test_year_starting_exactly_at_history_start_is_skipped():
    # History begins on the first trading day of 2026: the 2025 year-end close is unknown.
    s = [("2026-01-02", 100.0), ("2026-06-01", 110.0)]
    assert ytd_pct(s) == [] and ytd_drawdown_pct(s) == []
    assert ytd_pct([]) == [] and ytd_drawdown_pct([]) == []


def test_new_year_resets_base_and_peak():
    s = [("2025-12-30", 90.0), ("2025-12-31", 100.0), ("2026-06-01", 120.0), ("2026-12-31", 110.0),
         ("2027-01-04", 105.0)]
    ytd = dict(ytd_pct(s))
    dd = dict(ytd_drawdown_pct(s))
    assert ytd["2027-01-04"] == pytest.approx((105.0 / 110.0 - 1) * 100)
    assert dd["2027-01-04"] == pytest.approx((105.0 / 110.0 - 1) * 100)   # 2026 peak 120 not carried over
    assert dd["2026-12-31"] == pytest.approx((110.0 / 120.0 - 1) * 100)


def test_derived_registered_on_yahoo_spx_with_daily_stale_window():
    for sid in ("spx_ytd_pct", "spx_ytd_drawdown_pct"):
        assert DERIVED[sid][5] == ["yh_spx"]
        assert DERIVED[sid][3] <= 5
    out = compute_derived({"yh_spx": LIVE}, only={"spx_ytd_pct", "spx_ytd_drawdown_pct"})
    assert out["spx_ytd_pct"][-1][0] == "2026-12-16"


def test_t17_panel_is_bilingual_and_flags_us_seasonality():
    p = next(p for p in PANELS if p["id"] == "midterm")
    assert p["topic"] == "T17" and "中期选举年标普走势" in p["title"] and "美国股市季节性" in p["title"]
    assert [c["id"] for c in p["charts"]] == list(CARDS)
    assert p["charts"][1]["series"] == ["spx_ytd_pct"] and p["charts"][2]["series"] == ["spx_ytd_drawdown_pct"]
    for c in p["charts"]:
        assert any("一" <= ch <= "鿿" for ch in c["title"]), c["id"]
    ind = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))
    assert "T17" in ind["topics"] and ind["indicators"]["midterm_pattern"]["topic"] == "T17"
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
        assert ct["creator"] == "ClearValue" and ct["file"] in (F1, F2)
    got = {(ct["file"], ct["at"]) for ct in cv}
    for key in ((F1, "00:00:26"), (F1, "00:04:51"), (F1, "00:05:04"), (F1, "00:07:45"),
                (F2, "00:06:15"), (F2, "00:06:35"), (F2, "00:07:23")):
        assert key in got, key
    sh = [ct for cid in CARDS for ct in api["cards"][cid]["citations"] if not ct.get("external")]
    assert sh and {ct["date"] for ct in sh} == {"2026-01-20"}
    assert all(ct.get("url", "").startswith("https://youtu.be/") for ct in sh)


def test_us_seasonality_canada_note_and_cited_averages_are_observations_only():
    cfg = _cfg()
    text = " ".join(str(cfg["cards"][cid].get(k, "")) for cid in CARDS for k in ("attribution", "how_to_read"))
    assert "US equity seasonality" in text and "Canadian" in text and "4-year" in text
    for cid, val in (("spx_midterm_ytd", 7.1), ("spx_midterm_drawdown", -16)):
        hit = [t for t in cfg["cards"][cid]["thresholds"] if t["value"] == val]
        assert len(hit) == 1 and hit[0]["not_his"] is True and "op" not in hit[0]
        assert "NOT" in hit[0]["name"]
    for cid in CARDS:
        assert any(t["value"] is None for t in cfg["cards"][cid]["thresholds"]), cid


def test_no_alert_rules_and_questions_q37_q39_open():
    cfg = _cfg()
    assert "Q38" in cfg["cards"]["spx_midterm_level"]["open_questions"]
    assert "Q37" in cfg["cards"]["spx_midterm_ytd"]["open_questions"]
    assert "Q37" in cfg["cards"]["spx_midterm_drawdown"]["open_questions"]
    assert "Q39" in cfg["cards"]["spx_midterm_drawdown"]["open_questions"]
    for q in ("Q37", "Q38", "Q39"):
        assert cfg["open_questions"][q]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"] in {"spx_ytd_pct", "spx_ytd_drawdown_pct"}]


def test_cards_validate_against_panels():
    ids = {c["id"] for p in PANELS for c in p["charts"]}
    errs = cards_mod.validate(_cfg(), ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set())
    assert errs == []


def test_core_doc_names_clearvalue_and_links_readme():
    spec = importlib.util.spec_from_file_location("gen_core_docs", ROOT / "tools" / "gen_core_docs.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.main(check=True) == 0
    doc = (ROOT / "docs" / "core-midterm-pattern.md").read_text(encoding="utf-8")
    assert "ClearValue, NOT Shanghao" in doc and "second creator" not in doc
    assert "youtu.be/k4kMSTvRdiA?t=101" in doc and "youtu.be/k4kMSTvRdiA?t=1917" in doc
    assert "docs/core-midterm-pattern.md" in (ROOT / "README.md").read_text(encoding="utf-8")
