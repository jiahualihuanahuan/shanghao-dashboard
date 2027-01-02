"""T35: managed renminbi & reserve defence (Shanghao; daily concept pick 2027-01-02).

Uses synthetic Eastmoney payloads. No network and no transcript files.
"""
import json
import re
from pathlib import Path

import yaml

from app import derived
from app.panels import PANELS
from app.sources import GROUPS, eastmoney_cn

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ["cn_usdcny_managed", "cn_reserves_levels", "cn_reserves_yoy"]


def payload(rows):
    return json.dumps({"success": True, "result": {"data": rows}}).encode()


def test_reserves_report_registered_and_parsed():
    specs = eastmoney_cn.REPORTS["RPT_ECONOMY_GOLD_CURRENCY"]
    assert [s[0] for s in specs] == ["em_cn_fx_reserves", "em_cn_gold_reserves_usd"]
    assert [s[1] for s in specs] == ["FOREX", "GOLD_RESERVES"]
    assert "eastmoney_cn" in GROUPS and GROUPS["eastmoney_cn"]["key"] is None
    ids = {s[0] for s in GROUPS["eastmoney_cn"]["series"]}
    assert {"em_cn_fx_reserves", "em_cn_gold_reserves_usd"} <= ids

    rows = [
        {"REPORT_DATE": "2026-11-01 00:00:00", "FOREX": 33841.31, "GOLD_RESERVES": 2883.98},
        {"REPORT_DATE": "2025-11-01 00:00:00", "FOREX": "33463.72", "GOLD_RESERVES": 3106.47},
        {"REPORT_DATE": "2026-10-01 00:00:00", "FOREX": None, "GOLD_RESERVES": 3064.11},
        {"REPORT_DATE": "bad", "FOREX": 1, "GOLD_RESERVES": 1},
    ]
    out = eastmoney_cn.parse(payload(rows), {"em_cn_fx_reserves": "FOREX", "em_cn_gold_reserves_usd": "GOLD_RESERVES"})
    assert out["em_cn_fx_reserves"] == [("2025-11-01", 33463.72), ("2026-11-01", 33841.31)]
    assert out["em_cn_gold_reserves_usd"] == [
        ("2025-11-01", 3106.47), ("2026-10-01", 3064.11), ("2026-11-01", 2883.98)]


def test_fetch_includes_reserves_and_keeps_other_reports():
    calls = []

    def get(url):
        calls.append(url)
        if "RPT_ECONOMY_GOLD_CURRENCY" in url:
            return payload([{"REPORT_DATE": "2026-11-01 00:00:00", "FOREX": 33841.31, "GOLD_RESERVES": 2883.98}])
        return payload([])

    out = eastmoney_cn.fetch(get)
    assert out["em_cn_fx_reserves"] == [("2026-11-01", 33841.31)]
    assert out["em_cn_gold_reserves_usd"] == [("2026-11-01", 2883.98)]
    assert any("RPT_ECONOMY_GOLD_CURRENCY" in u for u in calls)


def test_reserve_yoy_matches_calendar_month():
    raw = {
        "em_cn_fx_reserves": [("2025-11-01", 33463.72), ("2026-10-01", 34051.78), ("2026-11-01", 33841.31)],
        "em_cn_gold_reserves_usd": [("2025-11-01", 3106.47), ("2026-11-01", 2883.98)],
    }
    full = derived.compute_derived(raw)
    fx = dict(full["cn_fx_reserves_yoy"])
    gold = dict(full["cn_gold_reserves_yoy"])
    assert round(fx["2026-11-01"], 2) == 1.13
    assert "2026-10-01" not in fx  # no Oct 2025 observation
    assert round(gold["2026-11-01"], 2) == -7.16
    assert derived.deps_for("cn_fx_reserves_yoy") == ["em_cn_fx_reserves"]
    assert derived.compute_derived({}).get("cn_fx_reserves_yoy") in (None, [])


def test_panel_cards_and_open_questions():
    panels = [p for p in PANELS if p["topic"] == "T35"]
    assert len(panels) == 1 and panels[0]["id"] == "cny_reserves"
    assert "Shanghao" in panels[0]["title"]
    assert [c["id"] for c in panels[0]["charts"]] == NEW
    by_id = {c["id"]: c for c in panels[0]["charts"]}
    assert by_id["cn_usdcny_managed"]["series"] == ["fx_usdcny"]
    assert by_id["cn_reserves_levels"]["series"] == ["em_cn_fx_reserves", "em_cn_gold_reserves_usd"]
    assert by_id["cn_reserves_yoy"]["series"] == ["cn_fx_reserves_yoy", "cn_gold_reserves_yoy"]
    for c in panels[0]["charts"]:
        assert c["indicator"] == "cny_reserves"
        assert re.search(r"[\u4e00-\u9fff]", c["title"])

    cfg = yaml.safe_load((CONFIG / "cards.yaml").read_text(encoding="utf-8"))
    for cid in NEW:
        card = cfg["cards"][cid]
        assert "Shanghao" in card["attribution"] or "Shanghao" in card["his_view"]
        assert card["thresholds"] and all(t["value"] is None for t in card["thresholds"])
        assert set(card["open_questions"]) <= {"Q81", "Q82"}
        assert card["citations"]
        for c in card["citations"]:
            assert c.get("date") and c.get("file") and c.get("zh") and c.get("en")
            assert not c.get("other_creator")
    assert cfg["cards"]["cn_usdcny_managed"]["open_questions"] == ["Q81"]
    assert cfg["cards"]["cn_reserves_levels"]["open_questions"] == ["Q82"]
    for q in ("Q81", "Q82"):
        assert cfg["open_questions"][q]["status"] == "open"
        assert "Shanghao" in cfg["open_questions"][q]["question"]

    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    metrics = {"fx_usdcny", "em_cn_fx_reserves", "em_cn_gold_reserves_usd", "cn_fx_reserves_yoy", "cn_gold_reserves_yoy"}
    assert not [r for r in rules if r["metric"] in metrics and r.get("enabled", True) and "cny" not in str(r.get("id", ""))]


def test_indicator_keywords_and_doc():
    ind = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))
    assert ind["topics"]["T35"].startswith("Managed renminbi")
    entry = ind["indicators"]["cny_reserves"]
    assert entry["topic"] == "T35"
    for kw in entry["keywords"]:
        assert not any(ord(ch) < 32 for ch in kw)
        re.compile(kw, re.I)
    doc = (ROOT / "docs" / "core-cny-reserves.md").read_text(encoding="utf-8")
    for term in ("Shanghao", "T35", "Q81", "Q82", "外汇储备"):
        assert term in doc
