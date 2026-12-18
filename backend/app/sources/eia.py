"""US EIA Weekly Petroleum Status Report HTML tables (free, public, no API key).

Used for Shepherd M2 (Not Shanghao): US crude oil commercial stocks, SPR stocks, and refinery inputs,
converted from EIA's thousand-barrel units to million barrels (Mbbl) / million barrels per day (Mbbl/d)."""
from __future__ import annotations
import re

URL = "https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s={code}&f=W"
# series id -> (eia series code, label, unit, stale_days, decimals, scale)
TABLES = {
    "eia_crude_commercial": ("WCESTUS1", "US commercial crude oil stocks excl. SPR (EIA weekly)", "Mbbl", 14, 1, 1e-3),
    "eia_crude_spr": ("WCSSTUS1", "US Strategic Petroleum Reserve (SPR) crude stocks (EIA weekly)", "Mbbl", 14, 1, 1e-3),
    "eia_refinery_inputs": ("WCRRIUS2", "US refinery crude oil inputs (EIA weekly)", "Mbbl/d", 14, 2, 1e-3),
}
SERIES = [(sid, lab, unit, st, dec, "US EIA (weekly, no key)")
          for sid, (_c, lab, unit, st, dec, _sc) in TABLES.items()]

_ROW_RE = re.compile(r"<tr[^>]*>(.*?)</tr>", re.I | re.S)
_YM_RE = re.compile(r"""class=['"]B6['"][^>]*>.*?(\d{4})-[A-Za-z]{3}""", re.I | re.S)
_CELL_RE = re.compile(r"""class=['"](B5|B3)['"][^>]*>(.*?)</td>""", re.I | re.S)
_MD_RE = re.compile(r"^(\d{2})/(\d{2})$")


def parse_leaf_html(html: str, scale: float = 1e-3):
    """Parse EIA LeafHandler weekly HTML table into sorted [(YYYY-MM-DD, float)] pairs."""
    out = {}
    for rm in _ROW_RE.finditer(html):
        row = rm.group(1)
        ym = _YM_RE.search(row)
        if not ym:
            continue
        year = ym.group(1)
        cells = _CELL_RE.findall(row)
        for i in range(0, len(cells) - 1, 2):
            if cells[i][0] != "B5" or cells[i + 1][0] != "B3":
                continue
            md = cells[i][1].replace("&nbsp;", "").strip()
            val = cells[i + 1][1].replace("&nbsp;", "").replace(",", "").strip()
            mdm = _MD_RE.match(md)
            if not mdm or not val:
                continue
            try:
                num = float(val)
            except ValueError:
                continue
            out[f"{year}-{mdm.group(1)}-{mdm.group(2)}"] = num * scale
    return sorted(out.items())


def fetch(get, env=None, only=None):
    out, errors = {}, []
    for sid, (code, _l, _u, _st, _dec, scale) in TABLES.items():
        if only and sid not in only:
            continue
        try:
            html = get(URL.format(code=code)).decode("utf-8", errors="ignore")
            pts = parse_leaf_html(html, scale=scale)
            if pts:
                out[sid] = pts
            else:
                errors.append(f"{code}: empty table")
        except Exception as e:
            errors.append(f"{code}: {e}")
    if not out:
        raise RuntimeError("; ".join(errors) or "no EIA series fetched")
    return out
