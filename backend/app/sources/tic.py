"""US Treasury TIC "Major Foreign Holders of Treasury Securities" (Table 5), free, no API key. Monthly.

Added for the Yen carry trade tab (T31, ClearValue, NOT Shanghao; daily concept pick 2026-12-25): ClearValue says
Japan could sell its US Treasuries to get dollars and defend the yen, which would push US yields up.

File: tab-separated text; a header row "Country  2026-10  2026-09 ..." then one row per country, newest month first.
Values are billions of dollars at month end, dated here as the first day of that month (YYYY-MM-01), like other
monthly series. Holdings change with valuation (bond prices) as well as with buying/selling, and TIC attributes
holdings by custodian, so a fall is not proof of Japanese selling.
The older mfh.txt file stopped at Jan 2023, so it is NOT used.
"""
from __future__ import annotations

URL = "https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/slt_table5.txt"
SERIES = [("tic_japan_ust", "Japan holdings of US Treasury securities (TIC Table 5, monthly)", "$bn", 100, 1,
           "US Treasury TIC (monthly, no key)")]


def parse(text: str, country: str = "Japan") -> list:
    months = None
    for line in text.splitlines():
        cells = [c.strip() for c in line.split("\t")]
        if cells and cells[0] == "Country":
            months = [c for c in cells[1:] if c]
            continue
        if months and cells and cells[0] == country:
            pts = {}
            for m, v in zip(months, cells[1:]):
                try:
                    pts[f"{m}-01"] = float(v.replace(",", ""))
                except ValueError:
                    continue
            return sorted(pts.items())
    return []


def fetch(get, env=None, only=None):
    pts = parse(get(URL).decode("utf-8", errors="ignore"))
    if not pts:
        raise RuntimeError("TIC Table 5: Japan row not found")
    return {"tic_japan_ust": pts}
