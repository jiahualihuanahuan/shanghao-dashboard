"""FRED API (needs a free key in FRED_API_KEY; without one the group reports needs_key, never an error)."""
from __future__ import annotations
import json
from datetime import datetime, timedelta, timezone

URL = ("https://api.stlouisfed.org/fred/series/observations?series_id={sid}&api_key={key}"
       "&file_type=json&observation_start={start}")
# id -> (fred series, label, unit, stale_days, decimals)
FRED = {
    "fred_hy_oas": ("BAMLH0A0HYM2", "ICE BofA US High Yield OAS", "%", 6, 2),
    "fred_bbb_oas": ("BAMLC0A4CBBB", "ICE BofA BBB US Corporate OAS", "%", 6, 2),
    "fred_ccc_oas": ("BAMLH0A3HYC", "ICE BofA CCC & lower OAS", "%", 6, 2),
    "fred_ig_oas": ("BAMLC0A0CM", "ICE BofA US Corporate (IG) OAS", "%", 6, 2),
    "fred_t10y2y": ("T10Y2Y", "10Y minus 2Y Treasury spread", "pp", 6, 2),
    "fred_dgs10": ("DGS10", "10Y Treasury (FRED)", "%", 6, 2),
    "fred_fedfunds": ("DFF", "Effective fed funds rate", "%", 6, 2),
    "fred_walcl": ("WALCL", "Fed total assets (weekly)", "$M", 14, 0),
    "fred_rrp": ("RRPONTSYD", "Overnight reverse repo", "$bn", 6, 1),
    "fred_nfci": ("NFCI", "Chicago Fed NFCI (financial conditions)", "idx", 14, 2),
    "fred_unrate": ("UNRATE", "Unemployment rate", "%", 50, 1),
    "fred_payems": ("PAYEMS", "Nonfarm payrolls (level, thousands)", "k", 50, 0),
    "fred_ahe": ("CES0500000003", "Average hourly earnings (private)", "USD", 50, 2),
    "fred_cpi": ("CPIAUCSL", "CPI all items (index)", "idx", 50, 1),
    "fred_core_cpi": ("CPILFESL", "Core CPI (index)", "idx", 50, 1),
    "fred_brent": ("DCOILBRENTEU", "Brent spot (EIA via FRED)", "USD/bbl", 7, 2),
    "fred_jp10y": ("IRLTLT01JPM156N", "Japan 10Y govt yield (OECD, monthly)", "%", 75, 2),
    "fred_usd_broad": ("DTWEXBGS", "Broad trade-weighted USD", "idx", 7, 2),
    # Interest on reserve balances (policy-rate floor): for the "collateralized lending rate minus policy rate" card.
    "fred_iorb": ("IORB", "Interest rate on reserve balances (IORB)", "%", 6, 2),
    # NY Fed ACM 10Y term premium (daily, lags a few days). Added for the transcript-review card "term_premium".
    "fred_term_premium": ("THREEFYTP10", "NY Fed ACM 10Y term premium", "%", 8, 2),
    # 10Y TIPS (inflation-indexed) constant-maturity yield = the market "real yield" (Fed H.15). Added for the Gold tab:
    # the second creator (Shepherd Capital Markets, not Shanghao) treats it as gold's opportunity cost.
    "fred_real10y": ("DFII10", "10Y TIPS real yield (Fed H.15)", "%", 6, 2),
    # OECD long-term (10Y) government bond yields, MONTHLY averages. Added for the Europe & France spread tab (T12,
    # daily concept pick 2026-12-16, Shanghao's France-Germany spread). Monthly averages hide daily peaks.
    "fred_fr10y": ("IRLTLT01FRM156N", "France 10Y govt yield (OECD, monthly avg)", "%", 75, 2),
    "fred_de10y": ("IRLTLT01DEM156N", "Germany 10Y govt yield (OECD, monthly avg)", "%", 75, 2),
    # US consumer health tab (T14, ClearValue Round 1 C4, ClearValue, NOT Shanghao). All need FRED_API_KEY like the
    # other FRED series. Dates are period STARTS, so "latest age" includes the publication lag:
    #  - PSAVERT / PCE / PCEC96: monthly, BEA "Personal Income and Outlays", released ~4 weeks after month end, so a
    #    fresh print is already ~55 days old by its date; 90 days tolerates one missed release.
    #  - DRCCLACBS: QUARTERLY (Fed Board charge-off & delinquency release), ~2 months after quarter end, so the latest
    #    point can be ~170 days old by its date; 230 days tolerates one missed release.
    "fred_psavert": ("PSAVERT", "US personal saving rate (BEA, monthly)", "%", 90, 1),
    "fred_pce_nom": ("PCE", "US nominal PCE (BEA, monthly, SAAR)", "$bn", 90, 1),
    "fred_pce_real": ("PCEC96", "US real PCE (BEA, monthly, chained 2017 $, SAAR)", "$bn", 90, 1),
    "fred_cc_delinq": ("DRCCLACBS", "US credit-card delinquency rate, all commercial banks (Fed, quarterly)", "%", 230, 2),
}
# Series fetched with their FULL available history (the dashboard computes percentile bands and the Sahm gap from them);
# everything else only needs ~800 days. FRED itself only carries ~3y of the ICE BofA spread series.
FULL_HISTORY = {"fred_hy_oas", "fred_bbb_oas", "fred_ccc_oas", "fred_ig_oas", "fred_term_premium", "fred_unrate", "fred_payems", "fred_fr10y", "fred_de10y",
                "fred_psavert", "fred_pce_nom", "fred_pce_real", "fred_cc_delinq"}
FULL_START = "1990-01-01"
SERIES = [(sid, lab, unit, st, dec, "FRED") for sid, (_f, lab, unit, st, dec) in FRED.items()]


class NeedsKey(Exception):
    pass


def parse_obs(raw: bytes):
    out = []
    for o in json.loads(raw).get("observations", []):
        try:
            out.append((o["date"], float(o["value"])))
        except (ValueError, KeyError):
            continue  # "." = missing
    return out


def fetch(get, env):
    key = (env.get("FRED_API_KEY") or "").strip()
    if not key:
        raise NeedsKey("FRED_API_KEY not set")
    start = (datetime.now(timezone.utc) - timedelta(days=800)).strftime("%Y-%m-%d")
    out, errors = {}, []
    for sid, (fid, *_r) in FRED.items():
        try:
            out[sid] = parse_obs(get(URL.format(sid=fid, key=key, start=FULL_START if sid in FULL_HISTORY else start)))
        except Exception as e:
            errors.append(f"{fid}: {str(e).replace(key, '***')}")
    if not out:
        raise RuntimeError("fred: nothing fetched; " + "; ".join(errors[:3]))
    if errors:
        out["__errors__"] = errors
    return out
