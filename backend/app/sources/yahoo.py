"""Yahoo Finance chart endpoint (UNOFFICIAL, undocumented; can change or rate-limit at any time).

One request per symbol, 2y of daily closes (range=2y since 2026-12-18); the latest bar is replaced by the delayed live price."""
from __future__ import annotations
import json
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

# range=2y (was 1y until 2026-12-18): 200-day averages / Z-scores (M5) and 60/200-day averages of
# relative-strength ratios (M6) need 200 trading days of warm-up, which left only ~50 output days
# with 1y of history. Existing charts still show their configured "days" window.
URL = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=1d&range=2y"
# series id -> (symbol, label, unit, decimals)
SYMBOLS = {
    "yh_spx": ("^GSPC", "S&P 500", "idx", 0),
    "yh_ndx": ("^NDX", "Nasdaq-100", "idx", 0),
    "yh_sox": ("^SOX", "PHLX Semiconductor (SOX)", "idx", 0),
    "yh_igv": ("IGV", "Software ETF (IGV)", "USD", 2),
    "yh_vix": ("^VIX", "VIX (live, delayed)", "pts", 2),
    "yh_vix3m": ("^VIX3M", "VIX3M (live, delayed)", "pts", 2),
    "yh_move": ("^MOVE", "ICE BofA MOVE index (rate vol)", "pts", 1),
    "yh_tnx": ("^TNX", "US 10Y yield (live, delayed)", "%", 3),
    "yh_tyx": ("^TYX", "US 30Y yield (live, delayed)", "%", 3),
    "yh_dxy": ("DX-Y.NYB", "US Dollar Index", "idx", 2),
    "yh_usdjpy": ("JPY=X", "USD/JPY (live)", "JPY", 2),
    "yh_nikkei": ("^N225", "Nikkei 225", "idx", 0),
    "yh_wti": ("CL=F", "WTI crude (front)", "USD/bbl", 2),
    "yh_brent": ("BZ=F", "Brent crude (front)", "USD/bbl", 2),
    "yh_ho": ("HO=F", "ULSD / heating oil (front)", "USD/gal", 3),
    "yh_ng": ("NG=F", "Natural gas (front)", "USD/MMBtu", 3),
    "yh_btc": ("BTC-USD", "Bitcoin (Yahoo)", "USD", 0),
    "yh_gold": ("GC=F", "Gold futures (front)", "USD/oz", 1),      # Gold tab (FRED no longer carries the LBMA price)
    "yh_silver": ("SI=F", "Silver futures (front)", "USD/oz", 2),
    # Gold miners ETF: numerator of the miners/gold ratio (daily pick 2026-12-18, second creator, Not Shanghao).
    "yh_gdx": ("GDX", "VanEck Gold Miners ETF (GDX)", "USD", 2),
    "yh_nvda": ("NVDA", "NVIDIA", "USD", 2),
    "yh_tsm": ("TSM", "TSMC (ADR)", "USD", 2),
    "yh_amd": ("AMD", "AMD", "USD", 2),
    "yh_intc": ("INTC", "Intel", "USD", 2),
    "yh_mu": ("MU", "Micron", "USD", 2),
    "yh_avgo": ("AVGO", "Broadcom", "USD", 2),
    "yh_smh": ("SMH", "Semiconductor ETF (SMH)", "USD", 2),
    "yh_crwv": ("CRWV", "CoreWeave", "USD", 2),
    "yh_msft": ("MSFT", "Microsoft", "USD", 2),
    "yh_amzn": ("AMZN", "Amazon", "USD", 2),
    "yh_googl": ("GOOGL", "Alphabet", "USD", 2),
    "yh_meta": ("META", "Meta", "USD", 2),
    # Hong Kong, China ADRs & A-shares tab (T20, Shanghao S4 & S5).
    "yh_hsi": ("^HSI", "Hang Seng Index (Hong Kong)", "pts", 0),
    "yh_hstech": ("3033.HK", "CSOP Hang Seng TECH Index ETF (3033.HK)", "HKD", 2),
    "yh_kweb": ("KWEB", "KraneShares CSI China Internet ETF (KWEB)", "USD", 2),
    "yh_ssec": ("000001.SS", "Shanghai Composite Index (SSE)", "pts", 0),
    "yh_csi300_etf": ("510300.SS", "Huatai-PineBridge CSI 300 ETF (510300.SS)", "CNY", 3),
    "yh_ashr": ("ASHR", "Xtrackers Harvest CSI 300 China A-Shares ETF (ASHR)", "USD", 2),
    # US banks & financials tab (T21, Shanghao S7). US equities, not Canadian.
    "yh_xlf": ("XLF", "Financial Select Sector SPDR ETF (XLF)", "USD", 2),
    "yh_kre": ("KRE", "SPDR S&P Regional Banking ETF (KRE)", "USD", 2),
    # Uranium & copper miners tab (T24, Shepherd Not Shanghao).
    "yh_ccj": ("CCJ", "Cameco Corp. (CCJ, uranium miner)", "USD", 2),
    "yh_uun": ("U-UN.TO", "Sprott Physical Uranium Trust (U.UN, TSX, CAD)", "CAD", 2),
    "yh_copper": ("HG=F", "Copper futures (COMEX front, USD/lb)", "USD/lb", 3),
    "yh_copx": ("COPX", "Global X Copper Miners ETF (COPX)", "USD", 2),
    "yh_fcx": ("FCX", "Freeport-McMoRan (FCX, copper/gold miner)", "USD", 2),
    "yh_ivn": ("IVN.TO", "Ivanhoe Mines (IVN.TO, TSX, CAD)", "CAD", 2),
    # Energy oil-beta & sector rotation tab (T25, Shepherd Not Shanghao).
    "yh_xeg": ("XEG.TO", "iShares S&P/TSX Capped Energy Index ETF (XEG.TO, Canada, CAD)", "CAD", 2),
    "yh_xle": ("XLE", "Energy Select Sector SPDR ETF (XLE, US, USD)", "USD", 2),
    "yh_gld": ("GLD", "SPDR Gold Shares ETF (GLD, USD)", "USD", 2),
    "yh_spy": ("SPY", "SPDR S&P 500 ETF Trust (SPY, USD)", "USD", 2),
    # Tech relative strength vs S&P 500 (M6, Shepherd, Not Shanghao). US sector ETF.
    "yh_xlk": ("XLK", "Technology Select Sector SPDR ETF (XLK, US, USD)", "USD", 2),
    # Portfolio oil beta for the remaining Canadian holdings (M11, Shepherd, Not Shanghao). All TSX, CAD.
    "yh_zeo": ("ZEO.TO", "BMO Equal Weight Oil & Gas Index ETF (ZEO.TO, Canada, CAD)", "CAD", 2),
    "yh_zut": ("ZUT.TO", "BMO Equal Weight Utilities Index ETF (ZUT.TO, Canada, CAD)", "CAD", 2),
    "yh_ppln": ("PPLN.TO", "Global X Equal Weight Canadian Pipelines Index ETF (PPLN.TO, Canada, CAD)", "CAD", 2),
    # Europe fiscal-spillover & USD-account equity relative strength (T12 supplement, Shanghao, daily pick 2026-12-20).
    "yh_eurusd": ("EURUSD=X", "EUR/USD spot exchange rate", "USD/EUR", 4),
    "yh_fez": ("FEZ", "SPDR EURO STOXX 50 ETF (FEZ, USD)", "USD", 2),
    "yh_ewg": ("EWG", "iShares MSCI Germany ETF (EWG, USD)", "USD", 2),
    # Private credit & BDC stress tab (T29, Shepherd Capital Markets, Not Shanghao; US listings, USD).
    "yh_bizd": ("BIZD", "VanEck BDC Income ETF (BIZD, USD)", "USD", 2),
    "yh_arcc": ("ARCC", "Ares Capital Corp BDC (ARCC, USD)", "USD", 2),
    "yh_obdc": ("OBDC", "Blue Owl Capital Corp BDC (OBDC, USD)", "USD", 2),
    "yh_hyg": ("HYG", "iShares iBoxx High Yield Corporate Bond ETF (HYG, USD)", "USD", 2),
    "yh_owl": ("OWL", "Blue Owl Capital Inc (OWL, USD)", "USD", 2),
    "yh_bx": ("BX", "Blackstone Inc (BX, USD)", "USD", 2),
    "yh_apo": ("APO", "Apollo Global Management Inc (APO, USD)", "USD", 2),
    "yh_kkr": ("KKR", "KKR & Co Inc (KKR, USD)", "USD", 2),
    "yh_cg": ("CG", "Carlyle Group Inc (CG, USD)", "USD", 2),
    # US housing freeze & builder pipeline supplement (T16, ClearValue, NOT Shanghao; US listings, USD).
    "yh_itb": ("ITB", "iShares U.S. Home Construction ETF (ITB, USD)", "USD", 2),
    "yh_xhb": ("XHB", "SPDR S&P Homebuilders ETF (XHB, USD)", "USD", 2),
    # AI power & grid bottleneck supplement (T6, Shanghao, daily concept pick 2026-12-23; US listings, USD).
    "yh_gev": ("GEV", "GE Vernova Inc (GEV, gas turbines & grid, USD)", "USD", 2),
    "yh_be": ("BE", "Bloom Energy Corp (BE, behind-the-meter fuel cells, USD)", "USD", 2),
    "yh_grid": ("GRID", "First Trust NASDAQ Clean Edge Smart Grid Infrastructure ETF (GRID, USD)", "USD", 2),
    "yh_xlu": ("XLU", "Utilities Select Sector SPDR Fund (XLU, USD)", "USD", 2),
    # Market breadth & concentration tab (T30, Shepherd Capital Markets, Not Shanghao; US listings, USD).
    "yh_rsp": ("RSP", "Invesco S&P 500 Equal Weight ETF (RSP, USD)", "USD", 2),
    "yh_iwm": ("IWM", "iShares Russell 2000 ETF (IWM, US small caps, USD)", "USD", 2),
    # Core-satellite portfolio tab (T33, Shepherd Capital Markets, Not Shanghao; US listings, USD).
    # SPY and NVDA are already registered above.
    "yh_tsla": ("TSLA", "Tesla, Inc. (TSLA, USD)", "USD", 2),
    "yh_soxx": ("SOXX", "iShares Semiconductor ETF (SOXX, USD)", "USD", 2),
}
# Daily trading VOLUME (M7, Shepherd, Not Shanghao). Stored as separate series yv_<name>.
# Volume is NOT turnover: turnover = volume / float shares, and free Yahoo history has no float.
# Volume / its own 21-day average equals turnover / its 21-day average only while float is unchanged.
VOLUME_SYMBOLS = {
    "yv_nvda": ("NVDA", "NVIDIA daily volume (NVDA, US)", "shares", 0),
    "yv_aem": ("AEM", "Agnico Eagle daily volume (AEM, US)", "shares", 0),
    "yv_gfi": ("GFI", "Gold Fields daily volume (GFI, US)", "shares", 0),
    "yv_kgc": ("KGC", "Kinross Gold daily volume (KGC, US)", "shares", 0),
    "yv_wpm": ("WPM", "Wheaton Precious Metals daily volume (WPM, US)", "shares", 0),
    "yv_fnv": ("FNV", "Franco-Nevada daily volume (FNV, US)", "shares", 0),
    "yv_paas": ("PAAS", "Pan American Silver daily volume (PAAS, US)", "shares", 0),
}
SERIES = [(sid, f"{lab} [Yahoo, unofficial]", unit, 4, dec, "Yahoo Finance (unofficial)")
          for sid, (_sym, lab, unit, dec) in SYMBOLS.items()]
SERIES += [(sid, f"{lab} [Yahoo, unofficial]", unit, 4, dec, "Yahoo Finance (unofficial)")
           for sid, (_sym, lab, unit, dec) in VOLUME_SYMBOLS.items()]


def parse_chart(raw: bytes):
    """Return [(date, close)] with the latest bar overridden by regularMarketPrice."""
    res = json.loads(raw)["chart"]["result"][0]
    meta = res.get("meta", {})
    off = meta.get("gmtoffset", 0) or 0
    ts = res.get("timestamp") or []
    closes = (res.get("indicators", {}).get("quote") or [{}])[0].get("close") or []
    by_day = {}
    for t, c in zip(ts, closes):
        if c is None:
            continue
        day = datetime.fromtimestamp(t + off, timezone.utc).strftime("%Y-%m-%d")
        by_day[day] = float(c)
    px, mt = meta.get("regularMarketPrice"), meta.get("regularMarketTime")
    if px is not None and mt:
        day = datetime.fromtimestamp(mt + off, timezone.utc).strftime("%Y-%m-%d")
        by_day[day] = float(px)
    return sorted(by_day.items())


def parse_volume(raw: bytes):
    """Return [(date, volume)] for bars with a close and a positive volume (M7).
    Zero or missing volume (holidays, bad bars) is dropped rather than stored as 0."""
    res = json.loads(raw)["chart"]["result"][0]
    meta = res.get("meta", {})
    off = meta.get("gmtoffset", 0) or 0
    ts = res.get("timestamp") or []
    quote = (res.get("indicators", {}).get("quote") or [{}])[0]
    closes = quote.get("close") or []
    vols = quote.get("volume") or []
    by_day = {}
    for t, c, v in zip(ts, closes, vols):
        if c is None or not v:
            continue
        day = datetime.fromtimestamp(t + off, timezone.utc).strftime("%Y-%m-%d")
        by_day[day] = float(v)
    return sorted(by_day.items())


def fetch(get, env=None, pause: float | None = None, only=None):
    if pause is None:
        pause = float((env or {}).get("YAHOO_PAUSE_S", 0.35))
    out, errors = {}, []
    for sid, (sym, *_r) in SYMBOLS.items():
        if only and sid not in only:
            continue
        try:
            out[sid] = parse_chart(get(URL.format(sym=quote(sym, safe=""))))
        except Exception as e:  # keep going; partial data is still useful
            errors.append(f"{sym}: {e}")
        if pause:
            time.sleep(pause)
    for sid, (sym, *_r) in VOLUME_SYMBOLS.items():
        if only and sid not in only:
            continue
        try:
            out[sid] = parse_volume(get(URL.format(sym=quote(sym, safe=""))))
        except Exception as e:  # keep going; partial data is still useful
            errors.append(f"{sym} volume: {e}")
        if pause:
            time.sleep(pause)
    if not out:
        raise RuntimeError("yahoo: no symbol fetched; " + "; ".join(errors[:3]))
    if errors:
        out["__errors__"] = errors
    return out
