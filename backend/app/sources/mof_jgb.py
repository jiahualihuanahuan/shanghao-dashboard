"""Japan Ministry of Finance (MOF) JGB constant-maturity yields (free, public, no API key). Daily.

Added for the Yen carry trade tab (T31, ClearValue, NOT Shanghao; daily concept pick 2026-12-25).

Two CSV files are merged so the series has history AND the latest days:
  * historical file (all years since 1974, updated monthly; ended 2026-11-30 when checked on 2026-12-25)
  * current-month file (December 2026 rows through 2026-12-24 when checked on 2026-12-25)
Rows in the current-month file win on overlapping dates. Missing values are written as "-" and skipped.
Columns: Date,1Y,2Y,3Y,4Y,5Y,6Y,7Y,8Y,9Y,10Y,... so 2Y is index 2 and 10Y is index 10.
Only the last KEEP_DAYS calendar days are kept (about 2 years, matching the Yahoo 2y window).
"""
from __future__ import annotations
import csv
import io
from datetime import date, timedelta

URL_HISTORY = "https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/historical/jgbcme_all.csv"
URL_CURRENT = "https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/jgbcme.csv"
KEEP_DAYS = 800
# series id -> (column index, label)
COLS = {
    "mof_jgb2y": (2, "Japan 2Y JGB yield (MOF, daily)"),
    "mof_jgb10y": (10, "Japan 10Y JGB yield (MOF, daily)"),
}
SERIES = [(sid, lab, "%", 7, 3, "Japan MOF JGB yields (daily, no key)") for sid, (_c, lab) in COLS.items()]


def _iso(d: str) -> str | None:
    parts = d.strip().split("/")
    if len(parts) != 3:
        return None
    try:
        return date(int(parts[0]), int(parts[1]), int(parts[2])).isoformat()
    except ValueError:
        return None


def parse(text: str) -> dict:
    """Parse one MOF CSV into {series_id: {date: value}}."""
    out = {sid: {} for sid in COLS}
    for row in csv.reader(io.StringIO(text)):
        if len(row) <= 10:
            continue
        day = _iso(row[0])
        if not day:
            continue
        for sid, (idx, _lab) in COLS.items():
            try:
                out[sid][day] = float(row[idx].strip())
            except ValueError:
                continue  # "-" or blank
    return out


def fetch(get, env=None, only=None):
    merged = {sid: {} for sid in COLS}
    errors = []
    for url in (URL_HISTORY, URL_CURRENT):  # current month last so it overrides
        try:
            part = parse(get(url).decode("utf-8", errors="ignore"))
            for sid in COLS:
                merged[sid].update(part[sid])
        except Exception as e:
            errors.append(f"{url.rsplit('/', 1)[-1]}: {e}")
    out = {}
    for sid, vals in merged.items():
        if only and sid not in only:
            continue
        if not vals:
            continue
        last = date.fromisoformat(max(vals))
        cutoff = (last - timedelta(days=KEEP_DAYS)).isoformat()
        out[sid] = sorted((d, v) for d, v in vals.items() if d >= cutoff)
    if not out:
        raise RuntimeError("; ".join(errors) or "no MOF JGB rows parsed")
    return out
