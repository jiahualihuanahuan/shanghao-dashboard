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
    # Italy 10Y BTP yield (OECD monthly avg): added 2026-12-20 (daily concept pick, Shanghao T12 supplement)
    # to track Eurozone periphery sovereign-spread contagion (BTP-Bund alongside OAT-Bund).
    "fred_it10y": ("IRLTLT01ITM156N", "Italy 10Y govt yield (OECD, monthly avg)", "%", 75, 2),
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
    # US fiscal & debt service tab (T15, ClearValue Round 2 C2, ClearValue, NOT Shanghao). All need FRED_API_KEY.
    # Dates are period STARTS, so "latest age" includes the publication lag:
    #  - GFDEGDQ188S: QUARTERLY (OMB "Debt to Gross Domestic Product Ratios"), gross federal debt / GDP. On
    #    2026-12-17 the latest point was Q2 2026 (dated 2026-04-01, ~260 days old), so 400 days tolerates a
    #    slow release without flagging a normal print as stale.
    #  - FYFSGDA188S: ANNUAL fiscal-year (OMB), dated Jan 1 of the fiscal year; latest FY2025 (dated 2025-01-01),
    #    ~715 days old on 2026-12-17; 900 days allows the next fiscal-year update to arrive late.
    #  - A091RC1Q027SBEA / FGRECPT: QUARTERLY SAAR (BEA NIPA, GDP release), ~1 month after quarter end, so the
    #    latest point is ~170 days old by its date; 230 days tolerates one missed release (as DRCCLACBS).
    "fred_debt_gdp": ("GFDEGDQ188S", "US federal debt: total public debt as % of GDP (OMB, quarterly)", "%", 400, 1),
    "fred_deficit_gdp": ("FYFSGDA188S", "US federal surplus (+) or deficit (-) as % of GDP (OMB, fiscal year)", "%", 900, 1),
    "fred_fed_interest": ("A091RC1Q027SBEA", "US federal interest payments (BEA NIPA, quarterly, SAAR)", "$bn", 230, 1),
    "fred_fed_receipts": ("FGRECPT", "US federal government current receipts (BEA NIPA, quarterly, SAAR)", "$bn", 230, 1),
    # US housing & mortgage tab (T16, ClearValue Round 3 C3, ClearValue, NOT Shanghao). All need FRED_API_KEY.
    #  - MORTGAGE30US: WEEKLY, Freddie Mac PMMS, dated the Thursday of release (average of applications from the
    #    prior Thursday through Wednesday); 14 days tolerates one missed week.
    #  - CSUSHPINSA: MONTHLY, S&P Cotality Case-Shiller national index, dated the 1st of the month; released on the
    #    last Tuesday about two months later (Sep 2026 released 2026-11-24), so a fresh print is ~85 days old by
    #    its date; 130 days tolerates one missed release.
    #  - MSACSR: MONTHLY, Census/HUD months' supply of NEW houses, dated the 1st; released ~3-4 weeks after month
    #    end (Oct 2026 released 2026-11-25), so ~55 days old; 100 days tolerates one missed release.
    #  - DGS10 (above) is reused for the mortgage-to-10Y spread; it keeps its ~800-day window, which is enough
    #    for the spread chart.
    "fred_mortgage30": ("MORTGAGE30US", "US 30-year fixed mortgage rate average (Freddie Mac PMMS, weekly)", "%", 14, 2),
    "fred_case_shiller": ("CSUSHPINSA", "S&P Cotality Case-Shiller US national home price index (monthly, NSA)", "idx", 130, 1),
    "fred_new_home_supply": ("MSACSR", "US monthly supply of new houses for sale (Census/HUD, months)", "months", 100, 1),
    # US housing freeze, seller price cuts & builder pipeline supplement (T16, ClearValue, NOT Shanghao; US data).
    #  - MEDDAYONMARUS / ACTLISCOUUS / PRIREDCOUUS: MONTHLY Realtor.com via FRED (from Jul 2016); released early
    #    the next month (Nov 2026 live by Dec 2026), so 75 days tolerates one missed release.
    #  - HOUST / PERMIT: MONTHLY Census/HUD residential construction (SAAR, thousands of units); 75 days tolerates
    #    one missed release. (EXHOSLUSM495S is omitted because NAR limits FRED to a rolling 13-month window.)
    "fred_housing_dom": ("MEDDAYONMARUS", "US median days on market (Realtor.com, monthly)", "days", 75, 0),
    "fred_active_listings": ("ACTLISCOUUS", "US active residential listing count (Realtor.com, monthly)", "listings", 75, 0),
    "fred_price_reduced": ("PRIREDCOUUS", "US price-reduced residential listing count (Realtor.com, monthly)", "listings", 75, 0),
    "fred_housing_starts": ("HOUST", "US housing starts (Census/HUD, monthly, SAAR, thousands)", "k SAAR", 75, 0),
    "fred_building_permits": ("PERMIT", "US building permits (Census/HUD, monthly, SAAR, thousands)", "k SAAR", 75, 0),
    # China property & local-debt restructuring tab (T19, Shanghao S3). BIS quarterly series via FRED (need FRED_API_KEY).
    # BIS quarterly releases lag ~5-6 months; 300 days tolerates normal publication lag without false stale flags.
    "fred_cn_home_prices": ("QCNR628BIS", "China real residential property prices (BIS, quarterly, 2010=100)", "idx", 300, 1),
    "fred_cn_private_credit_gdp": ("QCNPAM770A", "China credit to private non-financial sector (% of GDP, BIS, quarterly)", "%", 300, 1),
    "fred_cn_corp_credit_gdp": ("QCNNAM770A", "China credit to non-financial corporations incl. LGFVs (% of GDP, BIS, quarterly)", "%", 300, 1),
    "fred_cn_hh_credit_gdp": ("QCNHAM770A", "China credit to households (% of GDP, BIS, quarterly)", "%", 300, 1),
    # US shelter & rent inflation supplement on Fed & labor tab (T3, Shanghao S8). US CPI data, not Canadian.
    # Monthly BLS CPI components; 50-day stale threshold matches CPIAUCSL / CPILFESL.
    "fred_cpi_shelter": ("CUSR0000SAH1", "US CPI: Shelter (BLS, monthly, SA)", "idx", 50, 1),
    "fred_cpi_rent": ("CUSR0000SEHA", "US CPI: Rent of primary residence (BLS, monthly, SA)", "idx", 50, 1),
    "fred_cpi_oer": ("CUSR0000SEHC", "US CPI: Owners' equivalent rent of residences (BLS, monthly, SA)", "idx", 50, 1),
    # US labor slack & market rate-path pricing tab (T28, ClearValue, NOT Shanghao; US data, not Canadian).
    # All need FRED_API_KEY like the other FRED cards:
    #  - CIVPART / LNS12300060 / U6RATE: monthly BLS CPS series (same 50-day stale threshold as UNRATE).
    #  - DGS2: daily Fed H.15 2-Year Treasury constant-maturity yield (same 6-day stale threshold as DGS10 / DFF).
    "fred_civpart": ("CIVPART", "US civilian labor force participation rate (BLS, monthly, SA)", "%", 50, 1),
    "fred_prime_epop": ("LNS12300060", "US prime-age (25-54) employment-population ratio (BLS, monthly, SA)", "%", 50, 1),
    "fred_u6rate": ("U6RATE", "US broad underemployment rate U-6 (BLS, monthly, SA)", "%", 50, 1),
    "fred_dgs2": ("DGS2", "US 2-Year Treasury constant-maturity yield (Fed H.15, daily)", "%", 6, 2),
    # Private credit bank-contagion proxy (T29, Shepherd Capital Markets, Not Shanghao; US data, not Canadian).
    # Federal Reserve H.8 monthly NSA series (2015-present); 60-day stale threshold tolerates normal monthly release lag.
    "fred_bank_ndfi_loans": ("LNFACBM027NBOG", "US commercial bank loans to nondepository financial institutions (Fed H.8, monthly, NSA)", "$bn", 60, 1),
    # AI power & grid bottleneck supplement (T6, Shanghao, daily concept pick 2026-12-23; US BLS data, not Canadian).
    # Monthly CPI: Electricity in U.S. City Average (SA); same 50-day stale threshold as headline CPI.
    "fred_cpi_elec": ("CUSR0000SEHF01", "US CPI: Electricity in U.S. City Average (BLS, monthly, SA)", "idx", 50, 1),
}
# Series fetched with their FULL available history (the dashboard computes percentile bands and the Sahm gap from them);
# everything else only needs ~800 days. FRED itself only carries ~3y of the ICE BofA spread series.
FULL_HISTORY = {"fred_hy_oas", "fred_bbb_oas", "fred_ccc_oas", "fred_ig_oas", "fred_term_premium", "fred_unrate", "fred_payems", "fred_fr10y", "fred_de10y", "fred_it10y",
                "fred_psavert", "fred_pce_nom", "fred_pce_real", "fred_cc_delinq",
                "fred_debt_gdp", "fred_deficit_gdp", "fred_fed_interest", "fred_fed_receipts",
                "fred_mortgage30", "fred_case_shiller", "fred_new_home_supply",
                "fred_housing_dom", "fred_active_listings", "fred_price_reduced", "fred_housing_starts", "fred_building_permits",
                "fred_cn_home_prices", "fred_cn_private_credit_gdp", "fred_cn_corp_credit_gdp", "fred_cn_hh_credit_gdp",
                "fred_cpi_shelter", "fred_cpi_rent", "fred_cpi_oer", "fred_brent", "fred_cpi",
                "fred_civpart", "fred_prime_epop", "fred_u6rate",
                "fred_bank_ndfi_loans"}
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
