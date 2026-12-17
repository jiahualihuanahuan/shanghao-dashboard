"""ClearValue Round 1, C4: US consumer health tab (T14) - personal saving rate, nominal vs real PCE, credit-card
delinquency. Source: ClearValue (NOT Shanghao).

Checks: monthly YoY matched by calendar month, derived PCE series and the inflation wedge, FRED series registration
and stale windows that fit monthly/quarterly publication lags, bilingual T14 panel, cards labelled
'ClearValue · not Shanghao', exact ClearValue file names + timestamps, the US-not-Canadian note, 2.7% only as a cited
observation, alerts TBD with open questions Q28-Q30, and the generated core doc naming ClearValue."""
import importlib.util
from pathlib import Path

import pytest
import yaml

from app import cards as cards_mod
from app.derived import DERIVED, compute_derived, yoy_pct_monthly
from app.panels import PANELS
from app.sources.fred import FRED, FULL_HISTORY
from app.transcripts import load_videos

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
CARDS = ("us_saving_rate", "us_pce_yoy", "us_pce_wedge", "us_cc_delinquency")
SPEND = "Americans Are Spending More Money — But There's a BIG Problem.srt (ClearValue)"
GDP = "GDP Report： Americans Are Burning Through Their Savings.srt (ClearValue)"


def _cfg():
    return cards_mod.load_cards_file(CONFIG / "cards.yaml")


def test_yoy_matches_calendar_month_and_skips_gaps():
    s = [("2025-01-01", 100.0), ("2025-02-01", 200.0), ("2025-03-01", 50.0),
         ("2026-01-01", 110.0), ("2026-03-01", 45.0), ("2026-04-01", 10.0)]
    out = dict(yoy_pct_monthly(s))
    assert out["2026-01-01"] == pytest.approx(10.0)
    assert out["2026-03-01"] == pytest.approx(-10.0)
    # Feb 2026 is missing and Apr 2025 does not exist: neither may borrow a neighbouring row
    assert "2026-02-01" not in out and "2026-04-01" not in out and "2025-01-01" not in out


def test_pce_derived_series_and_wedge():
    nom = [("2025-10-01", 100.0), ("2026-10-01", 106.4)]
    real = [("2025-10-01", 100.0), ("2026-10-01", 102.5)]
    out = compute_derived({"fred_pce_nom": nom, "fred_pce_real": real},
                          only={"pce_nom_yoy", "pce_real_yoy", "pce_inflation_wedge"})
    assert out["pce_nom_yoy"][-1][1] == pytest.approx(6.4)
    assert out["pce_real_yoy"][-1][1] == pytest.approx(2.5)
    assert out["pce_inflation_wedge"][-1] == ("2026-10-01", pytest.approx(3.9))
    assert DERIVED["pce_inflation_wedge"][5] == ["fred_pce_nom", "fred_pce_real"]


def test_fred_series_registered_with_lags_that_fit_release_schedule():
    assert FRED["fred_psavert"][0] == "PSAVERT"
    assert FRED["fred_pce_nom"][0] == "PCE" and FRED["fred_pce_real"][0] == "PCEC96"
    assert FRED["fred_cc_delinq"][0] == "DRCCLACBS"
    for sid in ("fred_psavert", "fred_pce_nom", "fred_pce_real"):
        assert FRED[sid][3] >= 80          # monthly, dated at month start, released ~4 weeks after month end
    assert FRED["fred_cc_delinq"][3] >= 200  # quarterly, dated at quarter start, released ~2 months after quarter end
    assert {"fred_psavert", "fred_pce_nom", "fred_pce_real", "fred_cc_delinq"} <= FULL_HISTORY


def test_t14_panel_is_bilingual_and_flags_us_not_canadian():
    p = next(p for p in PANELS if p["id"] == "consumer")
    assert p["topic"] == "T14" and "美国消费" in p["title"] and "非加拿大" in p["title"]
    assert [c["id"] for c in p["charts"]] == list(CARDS)
    for c in p["charts"]:
        assert any("\u4e00" <= ch <= "\u9fff" for ch in c["title"]), c["id"]
    ind = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))
    assert "T14" in ind["topics"] and ind["indicators"]["us_consumer"]["topic"] == "T14"
    ids = [c["id"] for q in PANELS for c in q["charts"]]
    assert len(ids) == len(set(ids))


def test_cards_attribute_clearvalue_with_exact_files_and_times():
    cfg = _cfg()
    api = cards_mod.prepare(cfg, load_videos(CONFIG / "videos.csv"))
    for cid in CARDS:
        c = api["cards"][cid]
        assert "ClearValue" in c["attribution"] and "Not Shanghao" in c["attribution"], cid
    cv = [ct for cid in CARDS for ct in api["cards"][cid]["citations"] if ct.get("other_creator")]
    assert len(cv) == 11
    for ct in cv:
        assert ct["creator"] == "ClearValue" and ct["file"] in (SPEND, GDP)
    got = {(ct["file"], ct["at"]) for ct in cv}
    assert (GDP, "00:06:40") in got and (SPEND, "00:01:41") in got and (SPEND, "00:04:05") in got
    # Shanghao context citations stay separate, are real episodes, and carry video links
    sh = [ct for cid in CARDS for ct in api["cards"][cid]["citations"] if not ct.get("external")]
    assert {ct["date"] for ct in sh} == {"2024-09-17", "2024-07-23"}
    assert all(ct.get("url", "").startswith("https://youtu.be/") for ct in sh)


def test_us_not_canadian_note_and_cited_2_7_is_observation_only():
    cfg = _cfg()
    text = " ".join(str(cfg["cards"][cid].get(k, "")) for cid in CARDS for k in ("attribution", "how_to_read"))
    assert "not Canadian" in text and "StatCan" in text and "Equifax Canada" in text
    thr = cfg["cards"]["us_saving_rate"]["thresholds"]
    cited = [t for t in thr if t["value"] == 2.7]
    assert len(cited) == 1 and cited[0]["not_his"] is True and "op" not in cited[0]
    assert "NOT an alert" in cited[0]["name"]
    for cid in CARDS:
        assert any(t["value"] is None for t in cfg["cards"][cid]["thresholds"]), cid


def test_no_alert_rules_and_questions_q28_q30_open():
    cfg = _cfg()
    qs = {"us_saving_rate": "Q28", "us_pce_yoy": "Q29", "us_pce_wedge": "Q29", "us_cc_delinquency": "Q30"}
    for cid, q in qs.items():
        assert q in cfg["cards"][cid]["open_questions"], cid
        assert cfg["open_questions"][q]["status"] == "open"
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    metrics = {"fred_psavert", "fred_cc_delinq", "pce_nom_yoy", "pce_real_yoy", "pce_inflation_wedge"}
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
    doc = (ROOT / "docs" / "core-us-consumer.md").read_text(encoding="utf-8")
    assert "ClearValue, NOT Shanghao" in doc and "second creator" not in doc and "youtu.be/" in doc
    assert "docs/core-us-consumer.md" in (ROOT / "README.md").read_text(encoding="utf-8")
