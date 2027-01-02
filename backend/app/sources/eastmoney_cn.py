"""Eastmoney data centre: China macro series published by NBS and PBOC (free, public JSON, no API key).

Added for the China deflation, PMI & money-supply pulse tab (T32, Shanghao Jin, daily concept pick 2026-12-26).
Shanghao repeatedly calls China's deflation "severe" and says China exports deflation to the US. The FRED mirrors of
China CPI (CHNCPIALLMINMEI, CPALTT01CNM659N) stopped in 2025, so this adapter reads Eastmoney's public
datacenter-web JSON, which republishes:
  - NBS CPI, national YoY %            (RPT_ECONOMY_CPI, NATIONAL_SAME)
  - NBS PPI, YoY %                     (RPT_ECONOMY_PPI, BASE_SAME)
  - NBS manufacturing / non-manufacturing PMI (RPT_ECONOMY_PMI, MAKE_INDEX / NMAKE_INDEX)
  - PBOC M2 / M1 YoY %                 (RPT_ECONOMY_CURRENCY_SUPPLY, BASIC_CURRENCY_SAME / CURRENCY_SAME)
Checked 2026-12-26 against the NBS Nov 2026 CPI/PPI releases (CPI +0.6%, PPI +5.3%) and the PBOC Nov 2026
financial statistics report (M2 +7.1%, M1 +4.2%).

Response shape: {"success": true, "result": {"data": [{"REPORT_DATE": "2026-11-01 00:00:00", ...}, ...]}}.
Dates are month starts (YYYY-MM-01), like the other monthly series. Rows with a missing date or a missing /
non-numeric value are skipped for that series only; one failing report does not drop the others.
Note: PBOC revised the M1 definition from Jan 2025 (adds personal demand deposits and customer reserves of
non-bank payment institutions), with comparable back-history; M1 levels before/after are comparable only on
that revised basis.
The endpoint is undocumented; if it breaks, the T32 cards go stale and the Sources tab shows the error.
"""
from __future__ import annotations

import json

URL = ("https://datacenter-web.eastmoney.com/api/data/v1/get?reportName={report}&columns=ALL"
       "&pageSize=500&sortColumns=REPORT_DATE&sortTypes=-1")
SOURCE = "Eastmoney data centre (NBS / PBOC, monthly, no key)"

# report -> [(series id, field, label, unit, stale_days, decimals)]
# Monthly releases come ~9-31 days after month end and are dated the 1st, so a fresh print is up to ~60 days old
# by its date; 80 days tolerates one missed release.
REPORTS = {
    "RPT_ECONOMY_CPI": [
        ("em_cn_cpi_yoy", "NATIONAL_SAME", "China CPI, national YoY % (NBS, monthly)", "%", 80, 1),
    ],
    "RPT_ECONOMY_PPI": [
        ("em_cn_ppi_yoy", "BASE_SAME", "China PPI (industrial producer prices) YoY % (NBS, monthly)", "%", 80, 1),
    ],
    "RPT_ECONOMY_PMI": [
        ("em_cn_pmi_mfg", "MAKE_INDEX", "China manufacturing PMI (NBS, monthly)", "idx", 80, 1),
        ("em_cn_pmi_nonmfg", "NMAKE_INDEX", "China non-manufacturing PMI (NBS, monthly)", "idx", 80, 1),
    ],
    "RPT_ECONOMY_CURRENCY_SUPPLY": [
        ("em_cn_m2_yoy", "BASIC_CURRENCY_SAME", "China M2 YoY % (PBOC, monthly)", "%", 80, 1),
        ("em_cn_m1_yoy", "CURRENCY_SAME", "China M1 YoY % (PBOC, monthly)", "%", 80, 1),
    ],
    # Managed renminbi & reserve defence tab (T35, Shanghao, daily concept pick 2027-01-02).
    # Eastmoney labels both columns 亿美元 (USD 100 million). Gold reserves are a market value, so they
    # change with the gold price as well as with purchases or sales.
    "RPT_ECONOMY_GOLD_CURRENCY": [
        ("em_cn_fx_reserves", "FOREX", "China official FX reserves / 中国外汇储备 (PBOC, monthly)", "$100mn", 80, 1),
        ("em_cn_gold_reserves_usd", "GOLD_RESERVES", "China official gold reserves, market value / 中国黄金储备市值 (PBOC, monthly)", "$100mn", 80, 1),
    ],
}
SERIES = [(sid, lab, unit, st, dec, SOURCE)
          for specs in REPORTS.values() for sid, _f, lab, unit, st, dec in specs]


def _num(v):
    if v is None or isinstance(v, bool):
        return None
    try:
        f = float(str(v).replace(",", "").strip())
    except ValueError:
        return None
    return f if f == f else None  # drop NaN


def parse(raw: bytes | str, fields: dict) -> dict:
    """fields: {series id: column name}. Returns {series id: sorted [(YYYY-MM-DD, float)]}."""
    doc = json.loads(raw)
    rows = ((doc or {}).get("result") or {}).get("data") or []
    out = {sid: {} for sid in fields}
    for row in rows:
        if not isinstance(row, dict):
            continue
        d = str(row.get("REPORT_DATE") or "")[:10]
        if len(d) != 10 or d[4] != "-" or d[7] != "-":
            continue
        for sid, col in fields.items():
            v = _num(row.get(col))
            if v is not None:
                out[sid][d] = v
    return {sid: sorted(pts.items()) for sid, pts in out.items()}


def fetch(get, env=None, only=None):
    out, errors = {}, []
    for report, specs in REPORTS.items():
        fields = {sid: col for sid, col, *_ in specs if not only or sid in only}
        if not fields:
            continue
        try:
            parsed = parse(get(URL.format(report=report)), fields)
            got = False
            for sid, pts in parsed.items():
                if pts:
                    out[sid] = pts
                    got = True
            if not got:
                errors.append(f"{report}: no usable rows")
        except Exception as e:
            errors.append(f"{report}: {e}")
    if not out:
        raise RuntimeError("; ".join(errors) or "no Eastmoney China series fetched")
    return out
