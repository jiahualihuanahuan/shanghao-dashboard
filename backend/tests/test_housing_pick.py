"""ClearValue Round 3, C3: US housing & mortgage tab (T16) - 30Y mortgage rate, mortgage-to-10Y spread,
Case-Shiller national home price YoY, months' supply of new houses. Source: ClearValue (NOT Shanghao).

Checks: calendar-month YoY, spread alignment (same-day 10Y, else prior trading day; skip weeks before DGS10 starts),
FRED series registration and stale windows that fit weekly/monthly publication lags, bilingual T16 panel flagged
US-not-Canadian, cards labelled 'ClearValue · not Shanghao' with exact ClearValue file names + timestamps, Shanghao
context citations with video links, ClearValue's figures only as cited observations, no alert rules, open questions
Q34-Q36, core doc."""
import importlib.util
from pathlib import Path

import pytest
import yaml

from app import cards as cards_mod
from app.derived import DERIVED, compute_derived
from app.panels import PANELS
from app.sources.fred import FRED, FULL_HISTORY
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
CARDS = ("us_mortgage_30y", "us_mortgage_spread", "us_home_prices_yoy", "us_housing_supply")
CV_FILES = {
    "Housing Market Update： Truth About Home Prices & Mortgage Rates.srt (ClearValue)",
    "Housing Market： Did Baby Boomers Have It Easier？.srt (ClearValue)",
    "The Housing Market Is Now In Serious Trouble.srt (ClearValue)",
    "Mortgage Rates Are Going Higher Because of the Government.srt (ClearValue)",
}


def _cfg():
    return cards_mod.load_cards_file(CONFIG / "cards.yaml")


def test_case_shiller_yoy_matches_calendar_month():
    cs = [("2025-08-01", 329.848), ("2025-09-01", 328.877),
          ("2026-08-01", 336.779), ("2026-09-01", 335.754)]
    out = compute_derived({"fred_case_shiller": cs}, only={"case_shiller_yoy"})
    got = dict(out["case_shiller_yoy"])
    assert got["2026-09-01"] == pytest.approx((335.754 / 328.877 - 1) * 100, abs=1e-6)
    assert got["2026-08-01"] == pytest.approx((336.779 / 329.848 - 1) * 100, abs=1e-6)
    assert "2025-09-01" not in got                      # no value 12 months earlier
    assert DERIVED["case_shiller_yoy"][5] == ["fred_case_shiller"]


def test_case_shiller_yoy_skips_missing_month_without_shifting():
    # Aug 2025 missing: Aug 2026 must be skipped, not compared with Jul 2025.
    cs = [("2025-07-01", 300.0), ("2025-09-01", 328.877), ("2026-08-01", 336.779), ("2026-09-01", 335.754)]
    got = dict(compute_derived({"fred_case_shiller": cs}, only={"case_shiller_yoy"})["case_shiller_yoy"])
    assert "2026-08-01" not in got
    assert got["2026-09-01"] == pytest.approx((335.754 / 328.877 - 1) * 100)


def test_mortgage_spread_uses_same_day_or_prior_trading_day():
    mort = [("2026-11-19", 7.28), ("2026-11-26", 7.21), ("2026-12-10", 7.23)]
    # 2026-11-26 (Thanksgiving Thursday) has no DGS10 -> use 2026-11-25.
    dgs = [("2026-11-19", 5.04), ("2026-11-25", 4.85), ("2026-11-27", 4.80), ("2026-12-10", 4.93)]
    out = compute_derived({"fred_mortgage30": mort, "fred_dgs10": dgs}, only={"mortgage_10y_spread"})
    got = dict(out["mortgage_10y_spread"])
    assert got["2026-11-19"] == pytest.approx(7.28 - 5.04)
    assert got["2026-11-26"] == pytest.approx(7.21 - 4.85)      # prior day, never the later 11-27 value
    assert got["2026-12-10"] == pytest.approx(2.30, abs=1e-9)
    assert DERIVED["mortgage_10y_spread"][5] == ["fred_mortgage30", "fred_dgs10"]


def test_mortgage_spread_skips_weeks_before_10y_history_starts():
    mort = [("2024-01-04", 6.62), ("2026-12-10", 7.23)]
    dgs = [("2026-12-10", 4.93)]
    got = dict(compute_derived({"fred_mortgage30": mort, "fred_dgs10": dgs}, only={"mortgage_10y_spread"})["mortgage_10y_spread"])
    assert list(got) == ["2026-12-10"]


def test_fred_series_registered_with_lags_that_fit_release_schedule():
    assert FRED["fred_mortgage30"][0] == "MORTGAGE30US"
    assert FRED["fred_case_shiller"][0] == "CSUSHPINSA"
    assert FRED["fred_new_home_supply"][0] == "MSACSR"
    assert FRED["fred_dgs10"][0] == "DGS10"
    assert FRED["fred_mortgage30"][3] >= 14        # weekly Thursday release
    assert FRED["fred_case_shiller"][3] >= 120     # Sep 2026 dated 2026-09-01 released 2026-11-24 (~84 days old)
    assert FRED["fred_new_home_supply"][3] >= 90   # Oct 2026 dated 2026-10-01 released 2026-11-25 (~55 days old)
    assert {"fred_mortgage30", "fred_case_shiller", "fred_new_home_supply"} <= FULL_HISTORY


def test_t16_panel_is_bilingual_and_flags_us_not_canadian():
    p = next(p for p in PANELS if p["id"] == "housing")
    assert p["topic"] == "T16" and "美国房地产与房贷" in p["title"] and "非加拿大" in p["title"]
    assert [c["id"] for c in p["charts"]][:len(CARDS)] == list(CARDS)
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    ind = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))
    assert "T16" in ind["topics"] and ind["indicators"]["us_housing"]["topic"] == "T16"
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
        assert ct["creator"] == "ClearValue" and ct["file"] in CV_FILES
    assert {ct["file"] for ct in cv} == CV_FILES
    got = {(ct["file"], ct["at"]) for ct in cv}
    upd = "Housing Market Update： Truth About Home Prices & Mortgage Rates.srt (ClearValue)"
    assert (upd, "00:04:14") in got and (upd, "00:01:36") in got and (upd, "00:04:22") in got
    assert ("Housing Market： Did Baby Boomers Have It Easier？.srt (ClearValue)", "00:00:52") in got
    assert ("Mortgage Rates Are Going Higher Because of the Government.srt (ClearValue)", "00:05:37") in got
    assert ("The Housing Market Is Now In Serious Trouble.srt (ClearValue)", "00:07:09") in got
    sh = [ct for cid in CARDS for ct in api["cards"][cid]["citations"] if not ct.get("external")]
    assert {ct["date"] for ct in sh} == {"2024-07-16", "2026-10-13"}
    assert all(ct.get("url", "").startswith("https://youtu.be/") for ct in sh)


def test_us_not_canadian_note_and_cited_figures_are_observations_only():
    cfg = _cfg()
    text = " ".join(str(cfg["cards"][cid].get(k, "")) for cid in CARDS for k in ("attribution", "how_to_read"))
    assert "not Canadian" in text and "Bank of Canada" in text and "CREA" in text
    assert "6.19%" in text and "5.3 months" in text
    for cid, vals in (("us_mortgage_30y", (7,)), ("us_mortgage_spread", (2,))):
        thr = cfg["cards"][cid]["thresholds"]
        for v in vals:
            hit = [t for t in thr if t["value"] == v]
            assert len(hit) == 1 and hit[0]["not_his"] is True and "op" not in hit[0], (cid, v)
            assert "NOT" in hit[0]["name"]
    for cid in CARDS:
        assert any(t["value"] is None for t in cfg["cards"][cid]["thresholds"]), cid


def test_no_alert_rules_and_questions_q34_q36_open():
    cfg = _cfg()
    qs = {"us_mortgage_30y": "Q34", "us_mortgage_spread": "Q34", "us_home_prices_yoy": "Q35",
          "us_housing_supply": "Q35"}
    for cid, q in qs.items():
        assert q in cfg["cards"][cid]["open_questions"], cid
    assert "Q36" in cfg["cards"]["us_housing_supply"]["open_questions"]
    for q in ("Q34", "Q35", "Q36"):
        assert cfg["open_questions"][q]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    metrics = {"fred_mortgage30", "fred_case_shiller", "fred_new_home_supply", "case_shiller_yoy",
               "mortgage_10y_spread"}
    assert not [r for r in rules if r["metric"] in metrics]


def test_cards_validate_against_panels():
    ids = {c["id"] for p in PANELS for c in p["charts"]}
    errs = cards_mod.validate(_cfg(), ids, {v["date"] for v in load_videos(CONFIG / "videos.csv").values()}, set())
    assert errs == []


def test_core_doc_names_clearvalue_and_links_readme():
    spec = importlib.util.spec_from_file_location("gen_core_docs", ROOT / "tools" / "gen_core_docs.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.main(check=True) == 0
    doc = (ROOT / "docs" / "core-us-housing.md").read_text(encoding="utf-8")
    assert "ClearValue, NOT Shanghao" in doc and "second creator" not in doc
    assert "youtu.be/Ht1dsdL9Qio?t=1667" in doc and "youtu.be/xfiZFQJW3gk?t=194" in doc
    assert "docs/core-us-housing.md" in (ROOT / "README.md").read_text(encoding="utf-8")
