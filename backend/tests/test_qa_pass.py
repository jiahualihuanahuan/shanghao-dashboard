"""Q1-Q20 pass: Sahm rule, percentile bands, rolling correlation, Extras grouping, open-question structure."""
import math
from pathlib import Path

from app import cards as cards_mod
from app import derived
from app.transcripts import load_videos

CONFIG = Path(__file__).resolve().parents[2] / "config"


def _months(vals, start=(2025, 1)):
    y, m = start
    out = []
    for v in vals:
        out.append((f"{y}-{m:02d}-01", v))
        m += 1
        if m > 12:
            y, m = y + 1, 1
    return out


def test_sahm_gap_matches_hand_calculation():
    # 14 flat months at 4.0, then 4.3, 4.6, 4.9: 3m avg = 4.0 ... 4.1, 4.3, 4.6; previous-12m low of 3m averages = 4.0
    u = _months([4.0] * 14 + [4.3, 4.6, 4.9])
    g = derived.sahm_gap(u)
    assert g[-1][0] == u[-1][0]
    assert math.isclose(g[-1][1], 4.6 - 4.0, abs_tol=1e-9)           # 0.60 -> above the 0.50 trigger
    assert math.isclose(g[-3][1], (4.0 + 4.0 + 4.3) / 3 - 4.0, abs_tol=1e-9)
    assert all(abs(v) < 1e-9 for _, v in g[:10])                     # flat unemployment -> gap 0


def test_sahm_gap_excludes_current_month_from_the_low():
    # steady decline: the current 3m average is the lowest, the gap must be NEGATIVE (not 0): window excludes current month
    u = _months([5.0 - 0.05 * i for i in range(16)])
    assert derived.sahm_gap(u)[-1][1] < 0


def test_payroll_3m_average():
    lvl = _months([1000, 1100, 1090, 1180, 1190])                     # changes +100, -10, +90, +10
    ch = derived.monthly_change(lvl)
    assert [v for _, v in ch] == [100, -10, 90, 10]
    assert [round(v, 6) for _, v in derived.trailing_mean(ch, 3)] == [60.0, 30.0]


def test_rolling_corr_perfect_and_inverse():
    days = [(f"2026-01-{d:02d}", 0.0) for d in range(1, 29)]
    a = [(d, float(i * i % 7 + i)) for i, (d, _) in enumerate(days)]
    b = [(d, 2 * v + 1) for d, v in a]
    c = derived.rolling_corr(a, b, window=10)
    assert len(c) == len(a) - 1 - 10 + 1 and all(math.isclose(v, 1.0, abs_tol=1e-9) for _, v in c)
    inv = [(d, -v) for d, v in b]
    assert all(math.isclose(v, -1.0, abs_tol=1e-9) for _, v in derived.rolling_corr(a, inv, window=10))


def test_bands_report_years_and_percentile():
    s = [("2023-12-15", 1.0), ("2024-06-15", 2.0), ("2025-06-15", 3.0), ("2026-12-11", 4.0)]
    b = cards_mod.bands(s, (50, 90))
    assert b["n"] == 4 and b["start"] == "2023-12-15" and b["end"] == "2026-12-11" and b["years"] == 3.0
    assert b["latest"] == 4 and b["latest_pctile"] == 100.0 and b["levels"]["p50"] == 2.5
    assert cards_mod.bands([]) is None


def test_bands_cards_configured_and_attached(tmp_path):
    from app.service import Service
    from app.settings import Settings
    env = {"CONFIG_DIR": str(CONFIG), "DATA_DIR": str(tmp_path), "TRANSCRIPTS_DIR": str(tmp_path / "t"), "SCHEDULER": "0"}
    charts = {c["id"]: c for p in Service(Settings(env)).panels() for c in p["charts"]}
    for cid in ("hy", "ccc", "ig", "move", "vix", "term_premium"):
        assert charts[cid]["explain"]["bands"]["series"], cid        # configured in cards.yaml, not hardcoded in code
        assert "bands_data" in charts[cid]["explain"]                # None until data exists; filled from the DB otherwise


def test_extras_group_is_not_covered_cards_only(tmp_path):
    from app.service import Service
    from app.settings import Settings
    env = {"CONFIG_DIR": str(CONFIG), "DATA_DIR": str(tmp_path), "TRANSCRIPTS_DIR": str(tmp_path / "t"), "SCHEDULER": "0"}
    charts = {c["id"]: c for p in Service(Settings(env)).panels() for c in p["charts"]}
    extras = {k for k, c in charts.items() if c["extras"]}
    assert extras == {"vts", "pc", "es_am", "nikkei", "cot_jy", "cot_btc"}
    assert all(charts[k]["explain"]["coverage"] == "not_covered" for k in extras)
    assert not any(charts[k]["extras"] for k in ("sofr", "sofr_sp", "us10y", "sahm"))


def test_validate_rejects_extras_on_covered_card_and_uncovered_without_extras():
    videos = load_videos(CONFIG / "videos.csv")
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    from app.panels import PANELS
    ids = {c["id"] for p in PANELS for c in p["charts"]}
    dates = {v["date"] for v in videos.values()}
    cfg["cards"]["us10y"]["extras"] = True
    cfg["cards"]["vix"]["coverage"] = "not_covered"
    errs = "\n".join(cards_mod.validate(cfg, ids, dates, set()))
    assert "us10y: only not_covered cards may be in the Extras group" in errs
    assert "vix: not_covered card must be in Extras" in errs


def test_open_questions_resolved_with_answers_and_q18_open():
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    oq = cfg["open_questions"]
    assert {f"Q{i}" for i in range(1, 21)} <= set(oq)
    assert all(v["status"] == "resolved" and v["answer"] for k, v in oq.items() if k not in ("Q18", "Q21", "Q22", "Q23", "Q24", "Q25", "Q26", "Q27", "Q28", "Q29", "Q30", "Q31", "Q32", "Q33", "Q34", "Q35", "Q36", "Q37", "Q38", "Q39", "Q40", "Q41", "Q42", "Q43", "Q44", "Q45", "Q46", "Q47", "Q48", "Q49", "Q50", "Q51", "Q52", "Q53", "Q54", "Q55", "Q56", "Q57", "Q58", "Q59", "Q60", "Q61", "Q62", "Q63", "Q64", "Q65", "Q66", "Q67", "Q68", "Q69", "Q70", "Q71", "Q72", "Q73", "Q74", "Q75", "Q76", "Q77", "Q78", "Q79", "Q80", "Q81", "Q82"))
    assert oq["Q18"]["status"] == "open"


def test_config_values_for_qa_answers():
    cfg = cards_mod.load_cards_file(CONFIG / "cards.yaml")
    c = cfg["cards"]
    assert [t["value"] for t in c["us10y"]["thresholds"][:2]] == [5.5, 5.0]
    assert c["move"]["thresholds"][0]["value"] == 100
    assert c["sahm"]["thresholds"][0]["value"] == 0.5
    assert {t["value"] for t in c["nfp"]["thresholds"]} == {15, 30}
    assert 19.1 in [t["value"] for t in c["pe"]["thresholds"]]
    assert "unrate_ge_4" not in (CONFIG / "alerts.yaml").read_text(encoding="utf-8").replace("unrate_ge_4_6", "")


def test_new_video_ids_and_resolved_links():
    videos = load_videos(CONFIG / "videos.csv")
    assert videos["cjgVKvMvoVg"]["date"] == "2026-12-01"
    assert videos["yiQsFK031T0"]["date"] == "2026-12-08"
    assert videos["9YxxwEJZy_o"]["date"] == "2026-12-15"
    api = cards_mod.prepare(cards_mod.load_cards_file(CONFIG / "cards.yaml"), videos)
    ext = [c for c in api["cards"]["ai_debt"]["citations"] if c.get("external")]
    assert ext and ext[0]["video_id"] is None and ext[0]["url"].startswith("https://bidclub.ai/")
