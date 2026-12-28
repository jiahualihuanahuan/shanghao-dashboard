"""FINRA monthly margin statistics, free public XLSX download, no API key (T34, ClearValue, Not Shanghao).

FINRA reports debit balances (money customers owe brokers) and free credit balances in millions of US dollars.
Before February 2010 the two free-credit categories were reported as one combined amount in the cash-credit column.
This adapter stores debit balances and the sum of both free-credit categories, converted to billions of dollars.
Observations are dated YYYY-MM-01, consistent with the dashboard's other monthly series.
The URL, column headers and conversion live in config/indicators.yaml (margin_debt).
"""
from __future__ import annotations

import io
import math
import posixpath
import re
import zipfile
from xml.etree import ElementTree as ET

from .. import margin_debt

SOURCE = "FINRA margin statistics (monthly, no key)"
# Published in the third week of the following month. 100 days tolerates the publication lag and one missed release.
SERIES = [
    ("finra_margin_debt", "US margin debt: customer debit balances / 美国融资余额：客户借方余额", "$bn", 100, 1, SOURCE),
    ("finra_free_credit", "US broker free credit balances, cash + margin / 美国券商客户自由贷方余额", "$bn", 100, 1, SOURCE),
]


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _xml(z: zipfile.ZipFile, name: str):
    raw = z.read(name)
    if b"<!DOCTYPE" in raw or b"<!ENTITY" in raw:
        raise ValueError("FINRA margin statistics: XML declarations are not supported")
    return ET.fromstring(raw)


def _rows(raw: bytes) -> list:
    """Read the first worksheet as rows of {column letter: text}, supporting inline and shared strings."""
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in _xml(z, "xl/sharedStrings.xml"):
                shared.append("".join(t.text or "" for t in si.iter() if _local(t.tag) == "t"))
        workbook = _xml(z, "xl/workbook.xml")
        sheets = [e for e in workbook.iter() if _local(e.tag) == "sheet"]
        if not sheets:
            raise ValueError("FINRA margin statistics: workbook has no worksheet")
        rid = next((v for k, v in sheets[0].attrib.items() if _local(k) == "id"), None)
        rels = _xml(z, "xl/_rels/workbook.xml.rels")
        target = next((e.attrib.get("Target") for e in rels if e.attrib.get("Id") == rid), None)
        if not target:
            raise ValueError("FINRA margin statistics: worksheet relationship missing")
        sheet = target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("xl", target))
        rows = []
        for row in _xml(z, sheet).iter():
            if _local(row.tag) != "row":
                continue
            cells = {}
            for c in row:
                if _local(c.tag) != "c":
                    continue
                col = re.match(r"[A-Z]+", c.attrib.get("r", ""))
                if not col:
                    continue
                kind = c.attrib.get("t")
                value = next((e.text or "" for e in c if _local(e.tag) == "v"), "")
                if kind == "inlineStr":
                    value = "".join(t.text or "" for t in c.iter() if _local(t.tag) == "t")
                elif kind == "s":
                    value = shared[int(value)]
                cells[col.group()] = value.strip()
            rows.append(cells)
        return rows


def _norm(s: str) -> str:
    return " ".join(s.replace("’", "'").split()).casefold()


def _value(s: str, month: str, field: str) -> float:
    try:
        v = float(s.replace(",", ""))
    except (ValueError, AttributeError):
        raise ValueError(f"FINRA margin statistics: missing or invalid {field} for {month}: {s!r}") from None
    if not math.isfinite(v) or v < 0:
        raise ValueError(f"FINRA margin statistics: missing or invalid {field} for {month}: {s!r}")
    return v


def parse(raw: bytes, cfg: dict) -> dict:
    """Parse the workbook strictly: a changed header or malformed monthly row raises an error."""
    margin_debt.validate(cfg)
    rows = _rows(raw)
    columns = None
    keys = ("month_header", *margin_debt.HEADERS)
    start = 0
    for i, row in enumerate(rows):
        lookup = {_norm(v): k for k, v in row.items()}
        if _norm(cfg["month_header"]) in lookup:
            missing = [cfg[k] for k in keys if _norm(cfg[k]) not in lookup]
            if missing:
                raise ValueError("FINRA margin statistics: missing columns: " + ", ".join(missing))
            columns = {k: lookup[_norm(cfg[k])] for k in keys}
            start = i + 1
            break
    if columns is None:
        raise ValueError("FINRA margin statistics: header row not found")
    debt, credit = {}, {}
    for row in rows[start:]:
        month = row.get(columns["month_header"], "")
        if not re.fullmatch(r"\d{4}-\d{2}", month):
            continue  # blank rows and footnotes
        if not 1 <= int(month[5:]) <= 12:
            raise ValueError(f"FINRA margin statistics: invalid month {month}")
        d = month + "-01"
        if d in debt:
            raise ValueError(f"FINRA margin statistics: duplicate month {month}")
        dv = _value(row.get(columns["debt_header"], ""), month, "debit balance")
        cv = _value(row.get(columns["cash_credit_header"], ""), month, "free credit balance")
        if month >= cfg["separate_credit_from"]:
            cv += _value(row.get(columns["margin_credit_header"], ""), month, "margin-account free credit balance")
        debt[d] = dv * cfg["to_billions"]
        credit[d] = cv * cfg["to_billions"]
    return {cfg["debt_series"]: sorted(debt.items()), cfg["credit_series"]: sorted(credit.items())}


def fetch(get, env=None, only=None):
    # The service passes its own CONFIG_DIR; direct calls fall back to the process environment or the checkout.
    directory = (env or {}).get("CONFIG_DIR")
    if directory:
        token = margin_debt.config_dir_override.set(directory)
        try:
            cfg = margin_debt.load_config()
        finally:
            margin_debt.config_dir_override.reset(token)
    else:
        cfg = margin_debt.load_config()
    try:
        out = parse(get(cfg["url"]), cfg)
    except (zipfile.BadZipFile, KeyError, ET.ParseError, IndexError) as e:
        raise RuntimeError(f"FINRA margin statistics: unreadable workbook: {e}") from e
    if not out[cfg["debt_series"]]:
        raise RuntimeError("FINRA margin statistics: no monthly rows parsed")
    if only:
        out = {k: v for k, v in out.items() if k in only}
    return out
