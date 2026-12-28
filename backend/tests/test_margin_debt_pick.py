"""T34: US margin debt & deleveraging (ClearValue, NOT Shanghao; daily concept pick 2026-12-28).

All workbooks below are synthetic and built in memory; no network or transcript files are needed.
"""
import builtins
import io
import re
import shutil
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

import pytest
import yaml

from app import cards, collect, derived, ingest, margin_debt as md
from app.panels import PANELS
from app.service import Service
from app.settings import Settings
from app.sources import GROUPS, finra_margin

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
NEW = ["margin_debt_levels", "margin_debt_growth", "margin_debt_gap", "margin_debt_deleveraging", "margin_debt_credit"]


@pytest.fixture
def cfg():
    return dict(md.load_config())


def workbook(cfg, rows, shared=False, headers=None):
    """Build a minimal XLSX with the same structure as FINRA's download."""
    headers = headers or [cfg[k] for k in ("month_header", *md.HEADERS)]
    strings = []
    xml_rows = []
    for n, row in enumerate([headers, *rows], 1):
        cells = []
        for j, value in enumerate(row):
            if value is None:
                continue
            ref = f"{chr(65 + j)}{n}"
            if isinstance(value, (int, float)):
                cells.append(f'<c r="{ref}"><v>{value}</v></c>')
            elif shared:
                strings.append(str(value))
                cells.append(f'<c r="{ref}" t="s"><v>{len(strings) - 1}</v></c>')
            else:
                cells.append(f'<c r="{ref}" t="inlineStr"><is><t>{escape(str(value))}</t></is></c>')
        xml_rows.append(f'<row r="{n}">' + "".join(cells) + "</row>")
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("xl/workbook.xml", f'<workbook {ns} xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Data" sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>')
        z.writestr("xl/worksheets/sheet1.xml", f"<worksheet {ns}><sheetData>" + "".join(xml_rows) + "</sheetData></worksheet>")
        if shared:
            z.writestr("xl/sharedStrings.xml", f"<sst {ns}>" + "".join(f"<si><t>{escape(s)}</t></si>" for s in strings) + "</sst>")
    return buf.getvalue()


ROWS = [
    ["2026-11", 120000, 20000, 10000],
    ["2025-11", 100000, 25000, 15000],
    ["2010-01", 50000, 30000, None],
    ["Footnote", None, None, None],
]


@pytest.mark.parametrize("shared", [False, True])
def test_parse_units_sorting_and_historical_credit(cfg, shared):
    out = finra_margin.parse(workbook(cfg, ROWS, shared=shared), cfg)
    assert out["finra_margin_debt"] == [("2010-01-01", 50.0), ("2025-11-01", 100.0), ("2026-11-01", 120.0)]
    # Before February 2010 FINRA reported combined free credit in one column.
    assert out["finra_free_credit"] == [("2010-01-01", 30.0), ("2025-11-01", 40.0), ("2026-11-01", 30.0)]


def test_parse_uses_header_names_not_column_positions(cfg):
    headers = [cfg[k] for k in ("month_header", *md.HEADERS)]
    order = [3, 0, 2, 1]
    row = ["2026-11", "1,200", 200, 100]
    out = finra_margin.parse(workbook(cfg, [[row[i] for i in order]], headers=[headers[i] for i in order]), cfg)
    assert out["finra_margin_debt"] == [("2026-11-01", 1.2)]
    assert out["finra_free_credit"][0][1] == pytest.approx(0.3)


@pytest.mark.parametrize("bad", [None, "", "abc", -1, "nan", "inf"])
def test_parse_rejects_invalid_values(cfg, bad):
    with pytest.raises(ValueError, match="FINRA"):
        finra_margin.parse(workbook(cfg, [["2026-11", bad, 20, 10]]), cfg)


def test_parse_rejects_missing_credit_duplicates_and_changed_headers(cfg):
    with pytest.raises(ValueError, match="free credit"):
        finra_margin.parse(workbook(cfg, [["2010-02", 100, 20, None]]), cfg)
    with pytest.raises(ValueError, match="duplicate"):
        finra_margin.parse(workbook(cfg, [ROWS[0], ROWS[0]]), cfg)
    with pytest.raises(ValueError, match="invalid month"):
        finra_margin.parse(workbook(cfg, [["2026-13", 100, 20, 10]]), cfg)
    with pytest.raises(ValueError, match="missing columns"):
        finra_margin.parse(workbook(cfg, [], headers=["Year-Month", "Changed", "Other", "X"]), cfg)
    with pytest.raises(ValueError, match="header row"):
        finra_margin.parse(workbook(cfg, [], headers=["Changed"]), cfg)


def test_fetch_registration_selection_and_errors(cfg):
    raw = workbook(cfg, ROWS)
    calls = []

    def get(url):
        calls.append(url)
        return raw

    out = finra_margin.fetch(get, only={"finra_margin_debt"})
    assert list(out) == ["finra_margin_debt"]
    assert calls == [cfg["url"]]
    group = GROUPS["finra_margin"]
    assert group["key"] is None
    assert [s[0] for s in group["series"]] == ["finra_margin_debt", "finra_free_credit"]
    with pytest.raises(RuntimeError, match="unreadable"):
        finra_margin.fetch(lambda url: b"<html>not a workbook</html>")
    with pytest.raises(RuntimeError, match="no monthly rows"):
        finra_margin.fetch(lambda url: workbook(cfg, []))

    def offline(url):
        raise OSError("offline")
    with pytest.raises(OSError, match="offline"):
        finra_margin.fetch(offline)


def sample():
    return {
        "finra_margin_debt": [("2025-11-01", 100.0), ("2026-10-01", 150.0), ("2026-11-01", 120.0)],
        "finra_free_credit": [("2025-11-01", 50.0), ("2026-10-01", 0.0), ("2026-11-01", 40.0)],
        "yh_spx": [("2025-11-03", 90.0), ("2025-11-28", 100.0), ("2026-10-30", 120.0),
                   ("2026-11-30", 110.0), ("2026-12-24", 999.0)],
    }


def rounded(points):
    return [(d, round(v, 6)) for d, v in points]


def test_calculations_and_derived_registry(cfg):
    out = derived.compute_derived(sample(), only=set(md.OUTPUTS))
    assert rounded(out["margin_debt_yoy"]) == [("2026-11-01", 20.0)]
    assert rounded(out["margin_equity_yoy"]) == [("2026-11-01", 10.0)]
    assert rounded(out["margin_growth_gap"]) == [("2026-11-01", 10.0)]
    assert rounded(out["margin_debt_dd"]) == [("2025-11-01", 0.0), ("2026-10-01", 0.0), ("2026-11-01", -20.0)]
    assert rounded(out["margin_debt_credit_ratio"]) == [("2025-11-01", 2.0), ("2026-11-01", 3.0)]


def test_drawdown_uses_only_past_peaks_and_recovers(cfg):
    data = {"finra_margin_debt": [("2026-03-01", 120.0), ("2026-01-01", 100.0), ("2026-02-01", 80.0)]}
    assert rounded(md.calculate(data, cfg)["margin_debt_dd"]) == [
        ("2026-01-01", 0.0), ("2026-02-01", -20.0), ("2026-03-01", 0.0)]


def test_missing_months_and_empty_inputs(cfg):
    assert all(v == [] for v in md.calculate({}, cfg).values())
    data = sample()
    del data["finra_margin_debt"][0]
    out = md.calculate(data, cfg)
    assert out["margin_debt_yoy"] == [] and out["margin_growth_gap"] == []
    data = sample()
    del data["yh_spx"]
    out = md.calculate(data, cfg)
    assert out["margin_equity_yoy"] == [] and out["margin_growth_gap"] == []
    assert out["margin_debt_yoy"]  # FINRA-only indicators remain available


def test_month_end_excludes_partial_trailing_month():
    assert md.month_end_closes({"2026-11-27": 1, "2026-11-30": 2, "2026-12-24": 3}) == {
        "2026-11": 2}
    assert md.month_end_closes({"2026-11-30": 2}) == {"2026-11": 2}
    assert md.month_end_closes({}) == {}


@pytest.mark.parametrize("series,value", [
    ("finra_margin_debt", -1), ("finra_free_credit", float("nan")),
    ("yh_spx", 0), ("yh_spx", float("inf")),
])
def test_invalid_data_logged_and_empty(cfg, series, value, caplog):
    data = sample()
    data[series] = [(data[series][0][0], value)]
    with pytest.raises(ValueError, match="invalid value"):
        md.calculate(data, cfg)
    assert md.output(data, "margin_debt_dd") == []
    assert "invalid value" in caplog.text


@pytest.mark.parametrize("key,value", [
    ("comparison_months", None), ("comparison_months", 0), ("comparison_months", True),
    ("peak_basis", None), ("peak_basis", "rolling"), ("url", ""),
    ("to_billions", 0), ("equity_series", "finra_margin_debt"),
    ("debt_series", "other"), ("separate_credit_from", "unknown"),
])
def test_invalid_config_fails_clearly(cfg, key, value):
    cfg[key] = value
    with pytest.raises(md.ConfigError, match="config/indicators.yaml margin_debt"):
        md.validate(cfg)
    with pytest.raises(md.ConfigError, match="missing mapping"):
        md.validate(None)


def test_custom_config_directory_changes_dependencies_and_fetch(tmp_path, cfg):
    custom = tmp_path / "config"
    shutil.copytree(CONFIG, custom)
    path = custom / "indicators.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    data["margin_debt"]["equity_series"] = "yh_spy"
    data["margin_debt"]["url"] = "https://example.com/margin.xlsx"
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")

    assert derived.derived_meta(config_dir=custom)["margin_growth_gap"]["deps"] == ["finra_margin_debt", "yh_spy"]
    assert derived.deps_for("margin_growth_gap") == ["finra_margin_debt", "yh_spx"]
    base = sample()
    base["yh_spy"] = base.pop("yh_spx")
    out = derived.compute_derived(base, only={"margin_growth_gap"}, config_dir=custom)
    assert rounded(out["margin_growth_gap"]) == [("2026-11-01", 10.0)]

    calls = []
    def get(url):
        calls.append(url)
        return workbook(cfg, ROWS)
    finra_margin.fetch(get, {"CONFIG_DIR": str(custom)})
    assert calls == ["https://example.com/margin.xlsx"]

    del data["margin_debt"]
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    out = derived.compute_derived(base, only=set(md.OUTPUTS), config_dir=custom)
    assert not any(out.get(k) for k in md.OUTPUTS)


def test_stdlib_config_fallback(monkeypatch, cfg):
    real_import = builtins.__import__

    def no_yaml(name, *args, **kwargs):
        if name == "yaml":
            raise ImportError("PyYAML unavailable")
        return real_import(name, *args, **kwargs)

    md._cache.clear()
    try:
        with monkeypatch.context() as m:
            m.setattr(builtins, "__import__", no_yaml)
            assert md.load_config() == cfg
    finally:
        md._cache.clear()


def test_collection_and_service_panel(tmp_path, cfg):
    raw = workbook(cfg, ROWS)
    base, errors, unavailable = collect.collect(["margin_debt_dd"], {}, get=lambda url: raw)
    assert not errors and not unavailable
    assert base["finra_margin_debt"][-1] == ("2026-11-01", 120.0)

    settings = Settings(dict(CONFIG_DIR=str(CONFIG), DATA_DIR=str(tmp_path), TRANSCRIPTS_DIR=str(tmp_path),
                             DB_PATH=str(tmp_path / "test.sqlite"), SCHEDULER="0"))
    svc = Service(settings)
    status = ingest.run_group(svc.db, "finra_margin", {}, get=lambda url: raw)
    assert status["state"] == "ok"
    svc.db.upsert_series({"yh_spx": sample()["yh_spx"]})
    svc.invalidate()
    panel = next(p for p in svc.panels() if p.get("topic") == "T34")
    assert [c["id"] for c in panel["charts"]] == NEW
    for c in panel["charts"]:
        assert "ClearValue" in c["explain"]["attribution"]


def test_panel_cards_attribution_and_open_questions():
    panels = [p for p in PANELS if p["topic"] == "T34"]
    assert len(panels) == 1 and panels[0]["id"] == "margin_debt"
    assert "ClearValue" in panels[0]["title"] and "Not Shanghao" in panels[0]["title"]
    assert [c["id"] for c in panels[0]["charts"]] == NEW
    config = yaml.safe_load((CONFIG / "cards.yaml").read_text(encoding="utf-8"))
    prepared = cards.prepare(config, {})
    for c in panels[0]["charts"]:
        assert c["indicator"] == "margin_debt"
        assert re.search(r"[\u4e00-\u9fff]", c["title"])
        card = config["cards"][c["id"]]
        assert "ClearValue · Not Shanghao" in card["attribution"]
        assert "not Canadian" in card["attribution"]
        assert "ClearValue" in card["his_view"]
        for term in ("CIRO", "CRA", "TFSA", "RRSP", "FHSA", "Regulation T"):
            assert term in card["how_to_read"]
        assert re.search(r"[\u4e00-\u9fff]", card["how_to_read"])
        assert card["thresholds"] and all(t["value"] is None for t in card["thresholds"])
        assert prepared["cards"][c["id"]]["threshold_status"] == "tbd"
        assert card["open_questions"]
        creator = [x for x in card["citations"] if x.get("other_creator")]
        assert creator and all(x["creator"] == "ClearValue" and "Margin Debt" in x["file"] for x in creator)
        for q in card["open_questions"]:
            assert q in ("Q79", "Q80")
            assert config["open_questions"][q]["status"] == "open"
            assert "ClearValue" in config["open_questions"][q]["question"]

    metrics = set(md.OUTPUTS) | {"finra_margin_debt", "finra_free_credit"}
    rules = yaml.safe_load((CONFIG / "alerts.yaml").read_text(encoding="utf-8"))["alerts"]
    assert not [r for r in rules if r["metric"] in metrics]


def test_indicator_keywords_and_generated_doc():
    ind = yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))
    assert "ClearValue" in ind["topics"]["T34"]
    entry = ind["indicators"]["margin_debt"]
    assert entry["topic"] == "T34"
    for kw in entry["keywords"]:
        assert not any(ord(ch) < 32 for ch in kw)
        re.compile(kw, re.I)
    assert r"\bFINRA\b" in entry["keywords"]
    doc = (ROOT / "docs" / "core-margin-debt.md").read_text(encoding="utf-8")
    for term in ("ClearValue", "NOT Shanghao", "T34", "Q79", "Q80", "CIRO", "CRA"):
        assert term in doc
