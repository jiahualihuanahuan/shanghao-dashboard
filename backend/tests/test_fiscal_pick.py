"""ClearValue Round 2, C2: US fiscal & debt service tab (T15) - gross debt/GDP, deficit/GDP, federal interest
payments, interest as % of federal current receipts. Source: ClearValue (NOT Shanghao).

Checks: same-quarter ratio (exact date match, never forward-filled), derived interest-to-receipts series, FRED series
registration and stale windows that fit quarterly/annual publication lags, bilingual T15 panel flagged US-not-Canadian,
cards labelled 'ClearValue · not Shanghao' with exact ClearValue file names + timestamps, Shanghao context citations with
video links, ClearValue's figures only as cited observations, no alert rules, open questions Q31-Q33, core doc."""
import importlib.util
from pathlib import Path

import pytest
import yaml

from app import cards as cards_mod
from app.derived import DERIVED, compute_derived, ratio_same_date
from app.panels import PANELS
from app.sources.fred import FRED, FULL_HISTORY
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
CARDS = ("us_debt_gdp", "us_deficit_gdp", "us_interest_outlays", "us_interest_to_receipts")
CV_FILES = {
    "U.S. National Debt： Government Announces Massive New Borrowing.srt (ClearValue)",
    "The United States is Headed for a Debt Crisis.srt (ClearValue)",
    "The Great Melt-Up： US Government will Manufacture a Crisis to Refinance National Debt.srt (ClearValue)",
    "The U.S. Can’t Afford a Recession — So They’ll Print Trillions.srt (ClearValue)",
    "US Government is Running Out of People to Borrow Money From.srt (ClearValue)",
}


def _cfg():
    return cards_mod.load_cards_file(CONFIG / "cards.yaml")


def test_ratio_same_date_never_borrows_another_quarter():
    num = [("2026-01-01", 1252.858), ("2026-04-01", 1279.734), ("2026-07-01", 1328.827)]
    den = [("2026-01-01", 5936.898), ("2026-07-01", 6096.990), ("2026-10-01", 0.0)]
    out = dict(ratio_same_date(num, den))
    assert out["2026-01-01"] == pytest.approx(1252.858 / 5936.898 * 100)
    assert out["2026-07-01"] == pytest.approx(1328.827 / 6096.990 * 100)
    assert "2026-04-01" not in out          # receipts missing for Q2: skipped, not filled from Q1
    assert ratio_same_date([("2026-10-01", 5.0)], [("2026-10-01", 0.0)]) == []   # zero denominator skipped


def test_interest_to_receipts_derived_series():
    out = compute_derived({"fred_fed_interest": [("2026-07-01", 1328.827)],
                           "fred_fed_receipts": [("2026-07-01", 6096.990)]},
                          only={"fed_interest_to_receipts"})
    assert out["fed_interest_to_receipts"][-1][1] == pytest.approx(21.79, abs=0.01)
    assert DERIVED["fed_interest_to_receipts"][5] == ["fred_fed_interest", "fred_fed_receipts"]


def test_fred_series_registered_with_lags_that_fit_release_schedule():
    assert FRED["fred_debt_gdp"][0] == "GFDEGDQ188S"
    assert FRED["fred_deficit_gdp"][0] == "FYFSGDA188S"
    assert FRED["fred_fed_interest"][0] == "A091RC1Q027SBEA"
    assert FRED["fred_fed_receipts"][0] == "FGRECPT"
    assert FRED["fred_debt_gdp"][3] >= 300       # quarterly; on 2026-12-17 the latest point (Q2) was ~260 days old
    assert FRED["fred_deficit_gdp"][3] >= 800    # annual fiscal year; FY2025 dated 2025-01-01 was ~715 days old
    for sid in ("fred_fed_interest", "fred_fed_receipts"):
        assert FRED[sid][3] >= 200              # quarterly BEA, ~1 month after quarter end
    assert {"fred_debt_gdp", "fred_deficit_gdp", "fred_fed_interest", "fred_fed_receipts"} <= FULL_HISTORY


def test_t15_panel_is_bilingual_and_flags_us_not_canadian():
    p = next(p for p in PANELS if p["id"] == "fiscal")
    assert p["topic"] == "T15" and "美国财政" in p["title"] and "非加拿大" in p["title"]
    assert [c["id"] for c in p["charts"]] == list(CARDS)
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    ind = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))
    assert "T15" in ind["topics"] and ind["indicators"]["us_fiscal"]["topic"] == "T15"
    ids = [c["id"] for q in PANELS for c in q["charts"]]
    assert len(ids) == len(set(ids))


def test_cards_attribute_clearvalue_with_exact_files_and_times():
    cfg = _cfg()
    api = cards_mod.prepare(cfg, load_videos(CONFIG / "videos.csv"))
    for cid in CARDS:
        c = api["cards"][cid]
        assert "ClearValue" in c["attribution"] and "Not Shanghao" in c["attribution"], cid
    cv = [ct for cid in CARDS for ct in api["cards"][cid]["citations"] if ct.get("other_creator")]
    assert len(cv) == 15
    for ct in cv:
        assert ct["creator"] == "ClearValue" and ct["file"] in CV_FILES
    assert {ct["file"] for ct in cv} == CV_FILES          # all five debt videos are cited
    got = {(ct["file"], ct["at"]) for ct in cv}
    crisis = "The United States is Headed for a Debt Crisis.srt (ClearValue)"
    assert (crisis, "00:08:51") in got and (crisis, "00:07:33") in got
    assert ("U.S. National Debt： Government Announces Massive New Borrowing.srt (ClearValue)", "00:03:38") in got
    sh = [ct for cid in CARDS for ct in api["cards"][cid]["citations"] if not ct.get("external")]
    assert {ct["date"] for ct in sh} == {"2025-05-20", "2026-09-01", "2026-11-10"}
    assert all(ct.get("url", "").startswith("https://youtu.be/") for ct in sh)


def test_us_not_canadian_note_and_cited_figures_are_observations_only():
    cfg = _cfg()
    text = " ".join(str(cfg["cards"][cid].get(k, "")) for cid in CARDS for k in ("attribution", "how_to_read"))
    assert "not Canadian" in text and "Finance Canada" in text
    for cid, vals in (("us_debt_gdp", (127, 100)), ("us_interest_to_receipts", (22,))):
        thr = cfg["cards"][cid]["thresholds"]
        for v in vals:
            hit = [t for t in thr if t["value"] == v]
            assert len(hit) == 1 and hit[0]["not_his"] is True and "op" not in hit[0], (cid, v)
            assert "NOT" in hit[0]["name"]
    for cid in CARDS:
        assert any(t["value"] is None for t in cfg["cards"][cid]["thresholds"]), cid


def test_no_alert_rules_and_questions_q31_q33_open():
    cfg = _cfg()
    qs = {"us_debt_gdp": "Q31", "us_deficit_gdp": "Q32", "us_interest_outlays": "Q33",
          "us_interest_to_receipts": "Q33"}
    for cid, q in qs.items():
        assert q in cfg["cards"][cid]["open_questions"], cid
        assert cfg["open_questions"][q]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    metrics = {"fred_debt_gdp", "fred_deficit_gdp", "fred_fed_interest", "fred_fed_receipts",
               "fed_interest_to_receipts"}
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
    doc = (ROOT / "docs" / "core-us-fiscal.md").read_text(encoding="utf-8")
    assert "ClearValue, NOT Shanghao" in doc and "second creator" not in doc and "youtu.be/" in doc
    assert "docs/core-us-fiscal.md" in (ROOT / "README.md").read_text(encoding="utf-8")
