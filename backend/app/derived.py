"""Derived / "best-of" series built from base adapter series. Stdlib only.

Naming: base ids are source-prefixed (yh_, cboe_, ust_, fred_, ...). Clean ids (us10y, vix, ...) are either the
freshest of several sources or a calculation. Nothing here produces trade signals - these are indicators."""
from __future__ import annotations

from . import core_satellite, margin_debt

Series = list  # [(date 'YYYY-MM-DD', float)] ascending


def pick(series: dict, *ids) -> Series:
    """Series (among ids) with the latest last-date; ties keep the order given."""
    best, best_d = [], ""
    for i in ids:
        s = series.get(i) or []
        if s and s[-1][0] > best_d:
            best, best_d = s, s[-1][0]
    return best


def ffill_align(a: Series, b: Series):
    """For each date in `a`, the latest `b` value at or before that date (skips dates before b starts)."""
    out, j, last = [], 0, None
    for d, v in a:
        while j < len(b) and b[j][0] <= d:
            last = b[j][1]
            j += 1
        if last is not None:
            out.append((d, v, last))
    return out


def _spread(a: Series, b: Series, f) -> Series:
    return [(d, f(x, y)) for d, x, y in ffill_align(a, b)]


def _drawdown(s: Series, n: int = 252) -> Series:
    out = []
    for i in range(len(s)):
        win = [v for _, v in s[max(0, i - n + 1): i + 1]]
        out.append((s[i][0], (s[i][1] / max(win) - 1.0) * 100.0))
    return out


def sahm_gap(unrate: Series) -> Series:
    """Sahm rule gap = 3-month average of the unemployment rate minus the lowest 3-month average of the PREVIOUS 12 months
    (St. Louis Fed 'real-time' definition). A reading >= 0.50 is the recession trigger. Monthly input."""
    avg = [(unrate[i][0], sum(v for _, v in unrate[i - 2:i + 1]) / 3.0) for i in range(2, len(unrate))]
    return [(avg[i][0], avg[i][1] - min(v for _, v in avg[max(0, i - 12):i])) for i in range(1, len(avg))]


def monthly_change(level: Series) -> Series:
    return [(level[i][0], level[i][1] - level[i - 1][1]) for i in range(1, len(level))]


def trailing_mean(s: Series, n: int = 3) -> Series:
    return [(s[i][0], sum(v for _, v in s[i - n + 1:i + 1]) / n) for i in range(n - 1, len(s))]


MA_WINDOW = 200      # trading days of the moving average (second-creator tutorial uses 200)
SLOPE_DAYS = 20      # slope = % change of the 200d average over this many trading days


def _ma200(s: Series, n: int = MA_WINDOW) -> Series:
    out, run = [], 0.0
    for i, (d, v) in enumerate(s):
        run += v
        if i >= n:
            run -= s[i - n][1]
        if i >= n - 1:
            out.append((d, run / n))
    return out


def ma200_zscore(s: Series, n: int = MA_WINDOW) -> Series:
    """Z-score of the close versus its own n-day average: (close - MA) / stdev of the last n closes.
    OUR implementation of the 'Z-Score' idea in the tutorial (the notebook code is not in the transcript)."""
    out = []
    for i in range(n - 1, len(s)):
        w = [v for _, v in s[i - n + 1:i + 1]]
        m = sum(w) / n
        sd = (sum((x - m) ** 2 for x in w) / n) ** 0.5
        if sd > 0:
            out.append((s[i][0], (s[i][1] - m) / sd))
    return out


def ma200_slope(s: Series, n: int = MA_WINDOW, k: int = SLOPE_DAYS) -> Series:
    """% change of the n-day average over the last k days ('slope of the 200-day line'; deep red = falling)."""
    ma = _ma200(s, n)
    return [(ma[i][0], 100.0 * (ma[i][1] / ma[i - k][1] - 1.0)) for i in range(k, len(ma))]


def net_liquidity(walcl_m: Series, tga_bn: Series, rrp_bn: Series) -> Series:
    """Fed net liquidity ($bn) = Fed total assets - Treasury General Account - overnight reverse repo, on each weekly
    WALCL date using the latest TGA / RRP value on or before it (formula explained in the second-creator liquidity video)."""
    import bisect

    def at(s, d):
        i = bisect.bisect_right([x[0] for x in s], d) - 1
        return s[i][1] if i >= 0 else None
    out = []
    for d, v in walcl_m:
        t, r = at(tga_bn, d), at(rrp_bn, d)
        if t is not None and r is not None:
            out.append((d, v / 1000.0 - t - r))
    return out


def yoy_pct_monthly(level: Series) -> Series:
    """Year-over-year % change of a MONTHLY series, matched by calendar month (YYYY-MM), not by row index, so a
    missing month cannot shift the comparison by one row. Months without a value 12 months earlier are skipped.
    Used for nominal vs real PCE (US consumer health tab, T14)."""
    by_month = {d[:7]: v for d, v in level}
    out = []
    for d, v in level:
        prev = by_month.get(f"{int(d[:4]) - 1:04d}-{d[5:7]}")
        if prev:
            out.append((d, (v / prev - 1.0) * 100.0))
    return out


def ratio_same_date(num: Series, den: Series) -> Series:
    """num / den * 100 for dates present in BOTH series (exact match). Zero or missing denominators are skipped.
    Used for the federal interest-to-receipts ratio (US fiscal tab, T15)."""
    d_by = dict(den)
    return [(d, v / d_by[d] * 100.0) for d, v in num if d_by.get(d)]


CORR_WINDOW = 60  # observations (trading days) in the rolling Brent / 10Y correlation


def rolling_corr(a: Series, b: Series, window: int = CORR_WINDOW, pct_a: bool = False,
                 sign_b: float = 1.0, pct_b: bool = False) -> Series:
    """Rolling Pearson correlation of DAILY CHANGES of a and b (dates aligned by forward fill). No alert is attached:
    the link is real but unstable (see config/cards.yaml, oil_rates_corr).
    pct_a=True uses the daily % change of a (a price such as gold) instead of its absolute change; b (a yield)
    always uses the absolute change in percentage points. Default False keeps the Brent/10Y card unchanged.
    sign_b=-1.0 flips the sign of b's change: for b = a bond YIELD, -change is a (duration-free) proxy for the bond
    PRICE return, so the result is a stock-vs-bond-PRICE return correlation (negative = bonds hedge stocks).
    Correlation is scale-free, so the unknown duration only matters through the sign. Default 1.0 = unchanged.
    pct_b=True uses the daily % change of b as well (b is a price such as the S&P 500), so two prices are compared
    return-to-return (silver/oil vs S&P 500 cards, T18). Default False keeps every earlier card unchanged."""
    pts = ffill_align(a, b)
    da = [(pts[i][0],
           (pts[i][1] / pts[i - 1][1] - 1.0) if pct_a and pts[i - 1][1] else pts[i][1] - pts[i - 1][1],
           sign_b * ((pts[i][2] / pts[i - 1][2] - 1.0) if pct_b and pts[i - 1][2]
                     else pts[i][2] - pts[i - 1][2])) for i in range(1, len(pts))]
    out = []
    for i in range(window - 1, len(da)):
        w = da[i - window + 1:i + 1]
        xs, ys = [x[1] for x in w], [x[2] for x in w]
        mx, my = sum(xs) / window, sum(ys) / window
        sxx = sum((x - mx) ** 2 for x in xs)
        syy = sum((y - my) ** 2 for y in ys)
        if sxx > 0 and syy > 0:
            out.append((w[-1][0], sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sxx * syy) ** 0.5))
    return out


def ytd_pct(s: Series) -> Series:
    """Calendar-year YTD % return of a daily price series.

    Base = last close of the previous calendar year. A year is emitted only when the series starts before that
    year (so the base exists); years whose base is outside the fetched history are skipped rather than guessed.
    Price returns, no dividends."""
    if not s:
        return []
    first = s[0][0]
    base = {}
    out = []
    prev_year, prev_val = None, None
    for d, v in s:
        y = d[:4]
        if prev_year is not None and y != prev_year:
            base[y] = prev_val          # last close of the previous year
        prev_year, prev_val = y, v
        b = base.get(y)
        if b and first < y + "-01-01":
            out.append((d, (v / b - 1.0) * 100.0))
    return out


def ytd_drawdown_pct(s: Series) -> Series:
    """Drawdown % from the running peak within the calendar year: (price / peak_ytd - 1) * 100.

    The peak starts at the previous year-end close (the YTD base), so a fall straight from the start of the year
    counts. Same coverage rule as ytd_pct: years whose previous year-end close is not in the history are skipped.
    Always <= 0."""
    if not s:
        return []
    first = s[0][0]
    out = []
    peak = {}
    prev_year, prev_val = None, None
    for d, v in s:
        y = d[:4]
        if prev_year is not None and y != prev_year and first < y + "-01-01":
            peak[y] = prev_val
        prev_year, prev_val = y, v
        if y in peak:
            peak[y] = max(peak[y], v)
            out.append((d, (v / peak[y] - 1.0) * 100.0))
    return out


# id -> (label, unit, decimals, stale_days, source, deps(list of base ids), func(series_map)->Series)

def yoy_pct_daily(level: Series) -> Series:
    """Year-over-year % change of a DAILY series, matching each date against the latest close on or before
    the same calendar date one year earlier (handles weekends/holidays without row-index drift)."""
    import bisect
    dates = [d for d, _ in level]
    out = []
    for d, v in level:
        y, m, day = int(d[:4]) - 1, d[5:7], d[8:10]
        target = f"{y:04d}-{m}-{day}"
        i = bisect.bisect_right(dates, target) - 1
        if i >= 0 and level[i][1]:
            out.append((d, (v / level[i][1] - 1.0) * 100.0))
    return out



def rolling_beta(asset: Series, bench: Series, window: int = CORR_WINDOW) -> Series:
    """Rolling OLS beta of daily % returns of asset vs bench: cov(ra, rb) / var(rb)."""
    pts = ffill_align(asset, bench)
    rets = []
    for i in range(1, len(pts)):
        if pts[i - 1][1] and pts[i - 1][2]:
            ra = pts[i][1] / pts[i - 1][1] - 1.0
            rb = pts[i][2] / pts[i - 1][2] - 1.0
            rets.append((pts[i][0], ra, rb))
    out = []
    for i in range(window - 1, len(rets)):
        w = rets[i - window + 1:i + 1]
        xs = [x[1] for x in w]
        ys = [x[2] for x in w]
        mx, my = sum(xs) / window, sum(ys) / window
        vyy = sum((y - my) ** 2 for y in ys)
        if vyy > 0:
            cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
            out.append((w[-1][0], cov / vyy))
    return out



def ma200_distance_pct(s: Series, n: int = MA_WINDOW) -> Series:
    """% distance of the close from its own n-day average: (close / MA_n - 1) * 100 (M5, Shepherd, Not Shanghao)."""
    ma = dict(_ma200(s, n))
    return [(d, (v / ma[d] - 1.0) * 100.0) for d, v in s if ma.get(d)]



RS_FAST = 60         # fast moving average (trading days) of a relative-strength ratio (M6)
RS_SLOW = 200        # slow moving average (trading days) of a relative-strength ratio (M6)


def ma_n(s: Series, n: int) -> Series:
    """Simple n-observation moving average (same rolling-sum method as _ma200)."""
    return _ma200(s, n)


def ma_spread(s: Series, fast: int = RS_FAST, slow: int = RS_SLOW) -> Series:
    """60/200-day cross gauge: fast MA minus slow MA of s, as % of the slow MA.
    Positive = 60-day average above the 200-day average (after a golden cross); negative = below (after a death cross).
    A sign change marks the cross. Used on sector / SPY relative-strength ratios (M6, Shepherd, Not Shanghao)."""
    f, sl = dict(ma_n(s, fast)), dict(ma_n(s, slow))
    return [(d, (f[d] / sl[d] - 1.0) * 100.0) for d, _ in s if d in f and sl.get(d)]



VOL_AVG_WINDOW = 21  # trading days in the average that daily volume is compared with (M7, matches his "21天")


def vol_vs_avg(s: Series, n: int = VOL_AVG_WINDOW) -> Series:
    """Daily volume divided by its trailing n-day average volume, including the current day.
    A VOLUME gauge, not turnover. Turnover = volume / float shares; if float shares are unchanged over
    the window, turnover / its 21-day average turnover equals this ratio. 1.0 = volume equal to its average."""
    out = []
    for i in range(n - 1, len(s)):
        w = [v for _, v in s[i - n + 1:i + 1]]
        m = sum(w) / n
        if m > 0:
            out.append((s[i][0], s[i][1] / m))
    return out


DERIVED = {
    "us10y": ("US 10Y yield (best of live/Treasury)", "%", 3, 4, "Yahoo (unofficial) / US Treasury",
              ["yh_tnx", "ust_10y"], lambda s: pick(s, "yh_tnx", "ust_10y")),
    "us30y": ("US 30Y yield (best of live/Treasury)", "%", 3, 4, "Yahoo (unofficial) / US Treasury",
              ["yh_tyx", "ust_30y"], lambda s: pick(s, "yh_tyx", "ust_30y")),
    "us2y": ("US 2Y par yield", "%", 2, 4, "US Treasury", ["ust_2y"], lambda s: s.get("ust_2y") or []),
    "curve_10y2y": ("10Y-2Y slope", "pp", 2, 4, "Yahoo / US Treasury", ["yh_tnx", "ust_10y", "ust_2y"],
                    lambda s: _spread(pick(s, "yh_tnx", "ust_10y"), s.get("ust_2y") or [], lambda x, y: x - y)),
    "curve_10y3m": ("10Y-3M slope", "pp", 2, 4, "Yahoo / US Treasury", ["yh_tnx", "ust_10y", "ust_3m"],
                    lambda s: _spread(pick(s, "yh_tnx", "ust_10y"), s.get("ust_3m") or [], lambda x, y: x - y)),
    "vix": ("VIX (best of live/Cboe)", "pts", 2, 4, "Yahoo (unofficial) / Cboe", ["yh_vix", "cboe_vix"],
            lambda s: pick(s, "yh_vix", "cboe_vix")),
    "vix3m": ("VIX3M (best of live/Cboe)", "pts", 2, 4, "Yahoo (unofficial) / Cboe", ["yh_vix3m", "cboe_vix3m"],
              lambda s: pick(s, "yh_vix3m", "cboe_vix3m")),
    "vix_term_ratio": ("VIX / VIX3M (>1 = term-structure inversion)", "x", 3, 4, "Yahoo (unofficial) / Cboe",
                       ["yh_vix", "cboe_vix", "yh_vix3m", "cboe_vix3m"],
                       lambda s: _spread(pick(s, "yh_vix", "cboe_vix"), pick(s, "yh_vix3m", "cboe_vix3m"),
                                         lambda x, y: x / y if y else float("nan"))),
    "skew": ("Cboe SKEW", "pts", 1, 4, "Cboe", ["cboe_skew"], lambda s: s.get("cboe_skew") or []),
    "move": ("MOVE index (rate-vol proxy)", "pts", 1, 4, "Yahoo (unofficial)", ["yh_move"],
             lambda s: s.get("yh_move") or []),
    "net_gex": ("SPX net gamma estimate ($bn/1%)", "$bn", 2, 4, "Cboe delayed chain (estimate)", ["gex_spx_est"],
                lambda s: s.get("gex_spx_est") or []),
    "usdjpy": ("USD/JPY (best of live/ECB)", "JPY", 2, 4, "Yahoo (unofficial) / ECB", ["yh_usdjpy", "fx_usdjpy"],
               lambda s: pick(s, "yh_usdjpy", "fx_usdjpy")),
    "btc": ("Bitcoin (best of Yahoo/CoinGecko)", "USD", 0, 3, "Yahoo (unofficial) / CoinGecko", ["yh_btc", "cg_btc"],
            lambda s: pick(s, "yh_btc", "cg_btc")),
    "brent": ("Brent (best of futures/FRED spot)", "USD/bbl", 2, 5, "Yahoo (unofficial) / FRED", ["yh_brent", "fred_brent"],
              lambda s: pick(s, "yh_brent", "fred_brent")),
    "diesel_crack": ("ULSD-Brent crack (HO*42 - Brent)", "USD/bbl", 1, 4, "Yahoo (unofficial) futures",
                     ["yh_ho", "yh_brent"],
                     lambda s: _spread(s.get("yh_ho") or [], s.get("yh_brent") or [], lambda ho, br: ho * 42.0 - br)),
    "spx": ("S&P 500", "idx", 0, 4, "Yahoo (unofficial)", ["yh_spx"], lambda s: s.get("yh_spx") or []),
    "spx_drawdown_pct": ("S&P 500 drawdown from 52w high", "%", 1, 4, "Yahoo (unofficial)", ["yh_spx"],
                         lambda s: _drawdown(s.get("yh_spx") or [])),
    "sox": ("PHLX Semiconductor index", "idx", 0, 4, "Yahoo (unofficial)", ["yh_sox"], lambda s: s.get("yh_sox") or []),
    "spx_z200": ("S&P 500 Z-score vs its 200-day average", "z", 2, 5, "Yahoo (calculated)", ["yh_spx"],
                 lambda s: ma200_zscore(s.get("yh_spx") or [])),
    "spx_ma200_slope": ("S&P 500 200-day average slope (% over 20 days)", "%", 2, 5, "Yahoo (calculated)", ["yh_spx"],
                        lambda s: ma200_slope(s.get("yh_spx") or [])),
    "fed_net_liquidity": ("Fed net liquidity (assets - TGA - reverse repo)", "$bn", 0, 14, "FRED / Treasury (calculated)",
                          ["fred_walcl", "tga_open", "fred_rrp"],
                          lambda s: net_liquidity(s.get("fred_walcl") or [], s.get("tga_open") or [], s.get("fred_rrp") or [])),
    "bbb_oas": ("US BBB corporate OAS", "%", 2, 6, "FRED", ["fred_bbb_oas"], lambda s: s.get("fred_bbb_oas") or []),
    "hy_oas": ("US HY OAS", "%", 2, 6, "FRED", ["fred_hy_oas"], lambda s: s.get("fred_hy_oas") or []),
    "ccc_oas": ("CCC & lower OAS", "%", 2, 6, "FRED", ["fred_ccc_oas"], lambda s: s.get("fred_ccc_oas") or []),
    "ig_oas": ("US IG OAS", "%", 2, 6, "FRED", ["fred_ig_oas"], lambda s: s.get("fred_ig_oas") or []),
    "sofr": ("SOFR", "%", 2, 5, "NY Fed", ["nyfed_sofr"], lambda s: s.get("nyfed_sofr") or []),
    "sofr_p99_spread": ("SOFR 99th pct - median", "pp", 2, 5, "NY Fed", ["nyfed_sofr_p99_spread"],
                        lambda s: s.get("nyfed_sofr_p99_spread") or []),
    "sahm_gap": ("Sahm rule gap (3m avg unemployment minus 12m low)", "pp", 2, 50, "FRED UNRATE (calculated)",
                 ["fred_unrate"], lambda s: sahm_gap(s.get("fred_unrate") or [])),
    "nfp_mom": ("Nonfarm payrolls, monthly change", "k", 0, 50, "FRED PAYEMS (calculated)", ["fred_payems"],
                lambda s: monthly_change(s.get("fred_payems") or [])),
    "nfp_3m": ("Nonfarm payrolls, 3-month average change", "k", 0, 50, "FRED PAYEMS (calculated)", ["fred_payems"],
               lambda s: trailing_mean(monthly_change(s.get("fred_payems") or []), 3)),
    "brent_us10y_corr60": ("Rolling 60-day correlation of daily changes: Brent vs US 10Y", "corr", 2, 5,
                           "Yahoo / Treasury / FRED (calculated)", ["yh_brent", "fred_brent", "yh_tnx", "ust_10y"],
                           lambda s: rolling_corr(pick(s, "yh_brent", "fred_brent"), pick(s, "yh_tnx", "ust_10y"))),
    "sofr_iorb": ("SOFR minus IORB (repo funding vs policy floor)", "pp", 2, 6, "NY Fed / FRED (calculated)",
                  ["nyfed_sofr", "fred_iorb"],
                  lambda s: _spread(s.get("nyfed_sofr") or [], s.get("fred_iorb") or [], lambda x, y: x - y)),
    "unrate": ("Unemployment rate", "%", 1, 50, "FRED", ["fred_unrate"], lambda s: s.get("fred_unrate") or []),
    # Gold tab (second creator's concepts; see config/cards.yaml: gold, real10y, gold_real_corr, gs_ratio)
    "gold_silver_ratio": ("Gold / silver price ratio (ounces of silver per ounce of gold)", "x", 1, 4,
                          "Yahoo (unofficial) futures (calculated)", ["yh_gold", "yh_silver"],
                          lambda s: _spread(s.get("yh_gold") or [], s.get("yh_silver") or [],
                                            lambda g, v: g / v if v else float("nan"))),
    "gold_real10y_corr60": ("Rolling 60-day correlation: gold daily % change vs 10Y real-yield daily change", "corr", 2, 6,
                            "Yahoo (unofficial) / FRED (calculated)", ["yh_gold", "fred_real10y"],
                            lambda s: rolling_corr(s.get("yh_gold") or [], s.get("fred_real10y") or [], pct_a=True)),
    # Gold tab supplement (daily pick 2026-12-18, second creator, NOT Shanghao): gold-miner ETF price divided by the
    # gold futures price, on GDX trading dates (gold forward-filled). The LEVEL depends on the instruments chosen
    # (GDX/GC=F is about 0.02; the creator's chart read about 0.07 with a 38-year mean of about 0.17), so read the
    # direction and the change, not the level, and never compare it with his numbers.
    "gdx_gold_ratio": ("Gold miners / gold ratio (GDX price / gold futures price)", "x", 4, 4,
                       "Yahoo (unofficial) GDX and GC=F (calculated)", ["yh_gdx", "yh_gold"],
                       lambda s: _spread(s.get("yh_gdx") or [], s.get("yh_gold") or [],
                                         lambda m, g: m / g if g else float("nan"))),
    # Stocks vs bonds tab (T13, ClearValue, NOT Shanghao): S&P 500 daily % return vs the negative daily change of the
    # US 10Y yield (bond-price proxy). Positive = stocks and bond prices move together (bonds not hedging).
    "stock_bond_corr60": ("Rolling 60-day correlation: S&P 500 daily return vs 10Y bond-price proxy (-change in 10Y yield)",
                          "corr", 2, 5, "Yahoo (unofficial) / Treasury (calculated)", ["yh_spx", "yh_tnx", "ust_10y"],
                          lambda s: rolling_corr(s.get("yh_spx") or [], pick(s, "yh_tnx", "ust_10y"), pct_a=True,
                                                 sign_b=-1.0)),
    # Europe & France spread tab (T12, Shanghao): OAT minus Bund, monthly averages, in basis points (1 pp = 100 bp).
    "fr_de_spread_bp": ("France minus Germany 10Y yield spread (OAT-Bund, monthly avg)", "bp", 0, 75,
                        "FRED / OECD (calculated)", ["fred_fr10y", "fred_de10y"],
                        lambda s: _spread(s.get("fred_fr10y") or [], s.get("fred_de10y") or [],
                                          lambda fr, de: (fr - de) * 100.0)),
    # US consumer health tab (T14, ClearValue Round 1 C4, ClearValue, NOT Shanghao): nominal vs real PCE growth.
    # Nominal YoY minus real YoY is the "inflation wedge": how much of spending growth is just higher prices.
    "pce_nom_yoy": ("US nominal PCE, YoY % change", "%", 2, 90, "FRED / BEA (calculated)", ["fred_pce_nom"],
                    lambda s: yoy_pct_monthly(s.get("fred_pce_nom") or [])),
    "pce_real_yoy": ("US real PCE, YoY % change", "%", 2, 90, "FRED / BEA (calculated)", ["fred_pce_real"],
                     lambda s: yoy_pct_monthly(s.get("fred_pce_real") or [])),
    "pce_inflation_wedge": ("US PCE inflation wedge: nominal YoY minus real YoY (pp)", "pp", 2, 90,
                            "FRED / BEA (calculated)", ["fred_pce_nom", "fred_pce_real"],
                            lambda s: _spread(yoy_pct_monthly(s.get("fred_pce_nom") or []),
                                              yoy_pct_monthly(s.get("fred_pce_real") or []), lambda n, r: n - r)),
    # US fiscal & debt service tab (T15, ClearValue Round 2 C2, ClearValue, NOT Shanghao): interest burden.
    # BEA NIPA federal interest payments as % of federal current receipts, same quarter only (exact date match,
    # never forward-filled), so a missing quarter cannot pair interest with another quarter's receipts.
    "fed_interest_to_receipts": ("US federal interest payments as % of federal current receipts (BEA NIPA, quarterly)",
                                "%", 1, 230, "FRED / BEA (calculated)", ["fred_fed_interest", "fred_fed_receipts"],
                                lambda s: ratio_same_date(s.get("fred_fed_interest") or [],
                                                          s.get("fred_fed_receipts") or [])),
    # US housing & mortgage tab (T16, ClearValue Round 3 C3, ClearValue, NOT Shanghao).
    # Case-Shiller national home price index, year-over-year % (calendar-month match, like PCE YoY).
    "case_shiller_yoy": ("S&P Cotality Case-Shiller US national home price index, YoY %", "%", 2, 130,
                         "FRED / S&P (calculated)", ["fred_case_shiller"],
                         lambda s: yoy_pct_monthly(s.get("fred_case_shiller") or [])),
    # Mortgage premium over Treasuries: weekly MORTGAGE30US minus DGS10. For each PMMS Thursday, use the DGS10
    # value on that same date, or the latest prior trading day if the Thursday is a bond-market holiday
    # (ffill_align). Weeks before DGS10 history starts are skipped. Output is dated on the PMMS Thursday.
    "mortgage_10y_spread": ("US 30Y mortgage rate minus 10Y Treasury yield (weekly, pp)", "pp", 2, 14,
                            "FRED / Freddie Mac & Fed H.15 (calculated)", ["fred_mortgage30", "fred_dgs10"],
                            lambda s: _spread(s.get("fred_mortgage30") or [], s.get("fred_dgs10") or [],
                                              lambda m, y: m - y)),
    # Midterm-year S&P 500 pattern tab (T17, ClearValue Round 4 C5, ClearValue, NOT Shanghao).
    # Built on the existing Yahoo ^GSPC series (~2y of daily closes since 2026-12-18, no API key). FRED SP500 needs a key and its
    # licence keeps only ~10 years, so Yahoo is used. With ~2y of history the previous year-end close stays in the
    # window all year, and the previous calendar year's YTD is covered too. If a year's base were ever missing,
    # that year is skipped rather than guessed. Charts show the last 365 days.
    "spx_ytd_pct": ("S&P 500 calendar-year YTD return % (vs previous year-end close)", "%", 2, 4,
                    "Yahoo (unofficial, calculated)", ["yh_spx"], lambda s: ytd_pct(s.get("yh_spx") or [])),
    "spx_ytd_drawdown_pct": ("S&P 500 drawdown % from calendar-year (YTD) running peak", "%", 2, 4,
                             "Yahoo (unofficial, calculated)", ["yh_spx"],
                             lambda s: ytd_drawdown_pct(s.get("yh_spx") or [])),
    # Silver & oil hedges tab (T18, ClearValue Round 5 C6, ClearValue, NOT Shanghao).
    # Gold / oil: barrels of Brent one ounce of gold buys (same forward-fill alignment as the gold/silver ratio).
    # Brent is used because it is the dashboard's existing oil benchmark (oil-rates chain, energy card).
    "gold_oil_ratio": ("Gold / oil price ratio (barrels of Brent per ounce of gold)", "bbl/oz", 1, 4,
                      "Yahoo (unofficial) futures (calculated)", ["yh_gold", "yh_brent"],
                      lambda s: _spread(s.get("yh_gold") or [], s.get("yh_brent") or [],
                                        lambda g, o: g / o if o else float("nan"))),
    # Rolling 60-day correlation of DAILY % RETURNS of a commodity future vs the S&P 500 (both legs in % returns).
    # Positive = moves with stocks (does not hedge equity falls); negative = tends to rise when stocks fall (hedge).
    # Gold is included as the benchmark hedge for comparison with silver.
    "silver_spx_corr60": ("Rolling 60-day correlation: silver daily % return vs S&P 500 daily % return",
                          "corr", 2, 5, "Yahoo (unofficial) futures/index (calculated)", ["yh_silver", "yh_spx"],
                          lambda s: rolling_corr(s.get("yh_silver") or [], s.get("yh_spx") or [], pct_a=True,
                                                 pct_b=True)),
    "gold_spx_corr60": ("Rolling 60-day correlation: gold daily % return vs S&P 500 daily % return",
                        "corr", 2, 5, "Yahoo (unofficial) futures/index (calculated)", ["yh_gold", "yh_spx"],
                        lambda s: rolling_corr(s.get("yh_gold") or [], s.get("yh_spx") or [], pct_a=True,
                                               pct_b=True)),
    "oil_spx_corr60": ("Rolling 60-day correlation: Brent daily % return vs S&P 500 daily % return",
                       "corr", 2, 5, "Yahoo (unofficial) futures/index (calculated)", ["yh_brent", "yh_spx"],
                       lambda s: rolling_corr(s.get("yh_brent") or [], s.get("yh_spx") or [], pct_a=True,
                                              pct_b=True)),
    # China property & local-debt tab (T19, Shanghao S3): 4-quarter YoY % of BIS real residential property prices.
    "cn_home_prices_yoy": ("China real residential property prices YoY (BIS via FRED)", "%", 1, 300,
                           "FRED / BIS QCNR628BIS (calculated)", ["fred_cn_home_prices"],
                           lambda s: yoy_pct_monthly(s.get("fred_cn_home_prices") or [])),
    # US banks & financials tab (T21, Shanghao S7): regional banks vs broad financials relative ratio.
    "kre_xlf_ratio": ("KRE / XLF ratio (US regional banks vs broad financials)", "x", 3, 4,
                      "Yahoo (unofficial, calculated)", ["yh_kre", "yh_xlf"],
                      lambda s: _spread(s.get("yh_kre") or [], s.get("yh_xlf") or [],
                                        lambda k, x: k / x if x else float("nan"))),
    # US shelter & rent inflation (T3 supplement, Shanghao S8; US CPI data, not Canadian).
    "cpi_shelter_yoy": ("US CPI Shelter YoY % (BLS via FRED CUSR0000SAH1)", "%", 2, 50,
                        "FRED / BLS (calculated)", ["fred_cpi_shelter"],
                        lambda s: yoy_pct_monthly(s.get("fred_cpi_shelter") or [])),
    "cpi_rent_yoy": ("US CPI Rent of primary residence YoY % (BLS via FRED CUSR0000SEHA)", "%", 2, 50,
                     "FRED / BLS (calculated)", ["fred_cpi_rent"],
                     lambda s: yoy_pct_monthly(s.get("fred_cpi_rent") or [])),
    "cpi_oer_yoy": ("US CPI Owners' equivalent rent (OER) YoY % (BLS via FRED CUSR0000SEHC)", "%", 2, 50,
                    "FRED / BLS (calculated)", ["fred_cpi_oer"],
                    lambda s: yoy_pct_monthly(s.get("fred_cpi_oer") or [])),
    # Oil x CPI danger zone tab (T22, Shepherd M1, Not Shanghao): daily Brent YoY % & US CPI YoY %.
    "brent_yoy_pct": ("Brent crude spot YoY % (FRED DCOILBRENTEU)", "%", 1, 7,
                      "FRED / EIA (calculated)", ["fred_brent"],
                      lambda s: yoy_pct_daily(s.get("fred_brent") or [])),
    "us_cpi_yoy": ("US CPI All Items YoY % (FRED CPIAUCSL)", "%", 2, 50,
                   "FRED / BLS (calculated)", ["fred_cpi"],
                   lambda s: yoy_pct_monthly(s.get("fred_cpi") or [])),
    # US crude days of supply tab (T23, Shepherd M2, Not Shanghao; US EIA weekly data, not Canadian).
    # Commercial stocks (Mbbl) divided by refinery crude inputs (Mbbl/d) = commercial days of supply.
    "us_crude_days_commercial": ("US commercial crude days of supply (commercial stocks / refinery inputs)", "days", 1, 14,
                                 "US EIA (calculated)", ["eia_crude_commercial", "eia_refinery_inputs"],
                                 lambda s: _spread(s.get("eia_crude_commercial") or [],
                                                   s.get("eia_refinery_inputs") or [],
                                                   lambda c, r: c / r if r else float("nan"))),
    "us_crude_days_total": ("US total crude days of supply incl. SPR ((commercial + SPR) / refinery inputs)", "days", 1, 14,
                            "US EIA (calculated)", ["eia_crude_commercial", "eia_crude_spr", "eia_refinery_inputs"],
                            lambda s: [(d, (c + sp) / r)
                                       for d, c, sp in ffill_align(s.get("eia_crude_commercial") or [],
                                                                   s.get("eia_crude_spr") or [])
                                       for r in [dict(s.get("eia_refinery_inputs") or []).get(d)]
                                       if r]),
    # Uranium & copper miners tab (T24, Shepherd Not Shanghao).
    "ccj_z200": ("CCJ Z-score vs its 200-day average", "z", 2, 5, "Yahoo (calculated)", ["yh_ccj"],
                 lambda s: ma200_zscore(s.get("yh_ccj") or [])),
    "ccj_drawdown_pct": ("CCJ drawdown from 52w high (%)", "%", 1, 4, "Yahoo (calculated)", ["yh_ccj"],
                         lambda s: _drawdown(s.get("yh_ccj") or [])),
    "uun_drawdown_pct": ("Sprott Physical Uranium Trust (U.UN) drawdown from 52w high (%)", "%", 1, 4,
                         "Yahoo (calculated)", ["yh_uun"], lambda s: _drawdown(s.get("yh_uun") or [])),
    "copper_drawdown_pct": ("Copper futures (HG=F) drawdown from 52w high (%)", "%", 1, 4,
                            "Yahoo (calculated)", ["yh_copper"], lambda s: _drawdown(s.get("yh_copper") or [])),
    "copx_drawdown_pct": ("Copper Miners ETF (COPX) drawdown from 52w high (%)", "%", 1, 4,
                          "Yahoo (calculated)", ["yh_copx"], lambda s: _drawdown(s.get("yh_copx") or [])),
    "ivn_copper_ratio": ("Ivanhoe Mines (IVN.TO, CAD) / Copper futures (HG=F, USD/lb) ratio", "x", 2, 4,
                         "Yahoo (calculated)", ["yh_ivn", "yh_copper"],
                         lambda s: _spread(s.get("yh_ivn") or [], s.get("yh_copper") or [],
                                           lambda ivn, cu: ivn / cu if cu else float("nan"))),
    # Energy positioning, oil beta & sector rotation tab (T25, Shepherd Not Shanghao).
    "xeg_oil_beta60": ("Canada Energy ETF (XEG.TO) rolling 60d beta vs WTI crude (CL=F)", "beta", 2, 5,
                       "Yahoo (calculated)", ["yh_xeg", "yh_wti"],
                       lambda s: rolling_beta(s.get("yh_xeg") or [], s.get("yh_wti") or [])),
    "xle_oil_beta60": ("US Energy ETF (XLE) rolling 60d beta vs WTI crude (CL=F)", "beta", 2, 5,
                       "Yahoo (calculated)", ["yh_xle", "yh_wti"],
                       lambda s: rolling_beta(s.get("yh_xle") or [], s.get("yh_wti") or [])),
    "xlf_spy_rs": ("Financials relative strength vs S&P 500 (XLF / SPY)", "x", 4, 4,
                   "Yahoo (calculated)", ["yh_xlf", "yh_spy"],
                   lambda s: _spread(s.get("yh_xlf") or [], s.get("yh_spy") or [],
                                     lambda a, b: a / b if b else float("nan"))),
    "xle_spy_rs": ("Energy relative strength vs S&P 500 (XLE / SPY)", "x", 4, 4,
                   "Yahoo (calculated)", ["yh_xle", "yh_spy"],
                   lambda s: _spread(s.get("yh_xle") or [], s.get("yh_spy") or [],
                                     lambda a, b: a / b if b else float("nan"))),
    "gld_spy_rs": ("Gold relative strength vs S&P 500 (GLD / SPY)", "x", 4, 4,
                   "Yahoo (calculated)", ["yh_gld", "yh_spy"],
                   lambda s: _spread(s.get("yh_gld") or [], s.get("yh_spy") or [],
                                     lambda a, b: a / b if b else float("nan"))),
    # 200-day MA distance & Z-score for commodities/miners (T26, Shepherd M5, Not Shanghao). Extends spx_z200.
    "gold_z200": ("Gold futures Z-score vs its 200-day average", "z", 2, 5, "Yahoo (calculated)", ["yh_gold"],
                  lambda s: ma200_zscore(s.get("yh_gold") or [])),
    "gold_dist200": ("Gold futures distance from its 200-day average (%)", "%", 1, 5, "Yahoo (calculated)", ["yh_gold"],
                     lambda s: ma200_distance_pct(s.get("yh_gold") or [])),
    "gdx_z200": ("GDX gold miners ETF Z-score vs its 200-day average", "z", 2, 5, "Yahoo (calculated)", ["yh_gdx"],
                 lambda s: ma200_zscore(s.get("yh_gdx") or [])),
    "gdx_dist200": ("GDX gold miners ETF distance from its 200-day average (%)", "%", 1, 5, "Yahoo (calculated)", ["yh_gdx"],
                    lambda s: ma200_distance_pct(s.get("yh_gdx") or [])),
    "ccj_dist200": ("CCJ distance from its 200-day average (%)", "%", 1, 5, "Yahoo (calculated)", ["yh_ccj"],
                    lambda s: ma200_distance_pct(s.get("yh_ccj") or [])),
    "uun_z200": ("Sprott Physical Uranium Trust (U.UN) Z-score vs its 200-day average", "z", 2, 5, "Yahoo (calculated)",
                 ["yh_uun"], lambda s: ma200_zscore(s.get("yh_uun") or [])),
    "uun_dist200": ("Sprott Physical Uranium Trust (U.UN) distance from its 200-day average (%)", "%", 1, 5,
                    "Yahoo (calculated)", ["yh_uun"], lambda s: ma200_distance_pct(s.get("yh_uun") or [])),
    "wti_z200": ("WTI crude futures Z-score vs its 200-day average", "z", 2, 5, "Yahoo (calculated)", ["yh_wti"],
                 lambda s: ma200_zscore(s.get("yh_wti") or [])),
    "wti_dist200": ("WTI crude futures distance from its 200-day average (%)", "%", 1, 5, "Yahoo (calculated)", ["yh_wti"],
                    lambda s: ma200_distance_pct(s.get("yh_wti") or [])),
    "xle_z200": ("US Energy ETF (XLE) Z-score vs its 200-day average", "z", 2, 5, "Yahoo (calculated)", ["yh_xle"],
                 lambda s: ma200_zscore(s.get("yh_xle") or [])),
    "xle_dist200": ("US Energy ETF (XLE) distance from its 200-day average (%)", "%", 1, 5, "Yahoo (calculated)", ["yh_xle"],
                    lambda s: ma200_distance_pct(s.get("yh_xle") or [])),
    "xeg_z200": ("Canada Energy ETF (XEG.TO) Z-score vs its 200-day average", "z", 2, 5, "Yahoo (calculated)", ["yh_xeg"],
                 lambda s: ma200_zscore(s.get("yh_xeg") or [])),
    "xeg_dist200": ("Canada Energy ETF (XEG.TO) distance from its 200-day average (%)", "%", 1, 5, "Yahoo (calculated)",
                    ["yh_xeg"], lambda s: ma200_distance_pct(s.get("yh_xeg") or [])),
    # Sector relative strength & 60/200-day cross (T25 supplement, Shepherd M6, Not Shanghao).
    "xlk_spy_rs": ("Tech relative strength vs S&P 500 (XLK / SPY)", "x", 4, 4,
                   "Yahoo (calculated)", ["yh_xlk", "yh_spy"],
                   lambda s: _spread(s.get("yh_xlk") or [], s.get("yh_spy") or [],
                                     lambda a, b: a / b if b else float("nan"))),
    "xlf_spy_rs_cross": ("Financials RS (XLF / SPY): 60d MA vs 200d MA spread (%)", "%", 2, 5,
                         "Yahoo (calculated)", ["yh_xlf", "yh_spy"],
                         lambda s: ma_spread(_spread(s.get("yh_xlf") or [], s.get("yh_spy") or [],
                                                     lambda a, b: a / b if b else float("nan")))),
    "xle_spy_rs_cross": ("Energy RS (XLE / SPY): 60d MA vs 200d MA spread (%)", "%", 2, 5,
                         "Yahoo (calculated)", ["yh_xle", "yh_spy"],
                         lambda s: ma_spread(_spread(s.get("yh_xle") or [], s.get("yh_spy") or [],
                                                     lambda a, b: a / b if b else float("nan")))),
    "gld_spy_rs_cross": ("Gold RS (GLD / SPY): 60d MA vs 200d MA spread (%)", "%", 2, 5,
                         "Yahoo (calculated)", ["yh_gld", "yh_spy"],
                         lambda s: ma_spread(_spread(s.get("yh_gld") or [], s.get("yh_spy") or [],
                                                     lambda a, b: a / b if b else float("nan")))),
    "xlk_spy_rs_cross": ("Tech RS (XLK / SPY): 60d MA vs 200d MA spread (%)", "%", 2, 5,
                         "Yahoo (calculated)", ["yh_xlk", "yh_spy"],
                         lambda s: ma_spread(_spread(s.get("yh_xlk") or [], s.get("yh_spy") or [],
                                                     lambda a, b: a / b if b else float("nan")))),
    # Canada vs US energy price ratio (T25 supplement, Shepherd M9, Not Shanghao).
    # XEG.TO trades in CAD, XLE in USD, so the raw price ratio mixes the CAD/USD exchange rate.
    "xeg_xle_ratio": ("Canada vs US energy price ratio (XEG.TO / XLE, CAD per USD)", "x", 4, 5,
                      "Yahoo (calculated)", ["yh_xeg", "yh_xle"],
                      lambda s: _spread(s.get("yh_xeg") or [], s.get("yh_xle") or [],
                                        lambda a, b: a / b if b else float("nan"))),
    "xeg_xle_ratio_usd": ("Canada vs US energy price ratio, XEG.TO converted to USD (XEG.TO / USD/CAD / XLE)", "x", 4, 5,
                          "Yahoo + ECB (calculated)", ["yh_xeg", "yh_xle", "fx_usdcad"],
                          lambda s: _spread(_spread(s.get("yh_xeg") or [], s.get("fx_usdcad") or [],
                                                    lambda a, fx: a / fx if fx else float("nan")),
                                            s.get("yh_xle") or [],
                                            lambda a, b: a / b if b else float("nan"))),
    # Portfolio oil beta, remaining Canadian ETFs (T25 supplement, Shepherd M11, Not Shanghao). U.UN = yh_uun (U-UN.TO).
    "zeo_oil_beta60": ("BMO Equal Weight Oil & Gas (ZEO.TO) rolling 60d beta vs WTI crude (CL=F)", "beta", 2, 5,
                       "Yahoo (calculated)", ["yh_zeo", "yh_wti"],
                       lambda s: rolling_beta(s.get("yh_zeo") or [], s.get("yh_wti") or [])),
    "zut_oil_beta60": ("BMO Equal Weight Utilities (ZUT.TO) rolling 60d beta vs WTI crude (CL=F)", "beta", 2, 5,
                       "Yahoo (calculated)", ["yh_zut", "yh_wti"],
                       lambda s: rolling_beta(s.get("yh_zut") or [], s.get("yh_wti") or [])),
    "ppln_oil_beta60": ("Canadian Pipelines (PPLN.TO) rolling 60d beta vs WTI crude (CL=F)", "beta", 2, 5,
                        "Yahoo (calculated)", ["yh_ppln", "yh_wti"],
                        lambda s: rolling_beta(s.get("yh_ppln") or [], s.get("yh_wti") or [])),
    "uun_oil_beta60": ("Sprott Physical Uranium Trust (U.UN, U-UN.TO) rolling 60d beta vs WTI crude (CL=F)", "beta", 2, 5,
                       "Yahoo (calculated)", ["yh_uun", "yh_wti"],
                       lambda s: rolling_beta(s.get("yh_uun") or [], s.get("yh_wti") or [])),
    # Volume vs its 21-day average (T27, Shepherd M7, Not Shanghao). Volume proxy, not turnover.
    "nvda_vol21": ("NVIDIA volume / its 21-day average volume (volume proxy, not turnover)", "x", 2, 5,
                   "Yahoo (calculated)", ["yv_nvda"], lambda s: vol_vs_avg(s.get("yv_nvda") or [])),
    "aem_vol21": ("Agnico Eagle volume / its 21-day average volume (volume proxy, not turnover)", "x", 2, 5,
                  "Yahoo (calculated)", ["yv_aem"], lambda s: vol_vs_avg(s.get("yv_aem") or [])),
    "gfi_vol21": ("Gold Fields volume / its 21-day average volume (volume proxy, not turnover)", "x", 2, 5,
                  "Yahoo (calculated)", ["yv_gfi"], lambda s: vol_vs_avg(s.get("yv_gfi") or [])),
    "kgc_vol21": ("Kinross volume / its 21-day average volume (volume proxy, not turnover)", "x", 2, 5,
                  "Yahoo (calculated)", ["yv_kgc"], lambda s: vol_vs_avg(s.get("yv_kgc") or [])),
    "wpm_vol21": ("Wheaton Precious Metals volume / its 21-day average volume (volume proxy, not turnover)", "x", 2, 5,
                  "Yahoo (calculated)", ["yv_wpm"], lambda s: vol_vs_avg(s.get("yv_wpm") or [])),
    "fnv_vol21": ("Franco-Nevada volume / its 21-day average volume (volume proxy, not turnover)", "x", 2, 5,
                  "Yahoo (calculated)", ["yv_fnv"], lambda s: vol_vs_avg(s.get("yv_fnv") or [])),
    "paas_vol21": ("Pan American Silver volume / its 21-day average volume (volume proxy, not turnover)", "x", 2, 5,
                   "Yahoo (calculated)", ["yv_paas"], lambda s: vol_vs_avg(s.get("yv_paas") or [])),
    # US labor slack & market rate-path pricing (T28, ClearValue, NOT Shanghao; US data, not Canadian).
    "u6_u3_wedge": ("US broad-vs-headline labor slack wedge: U-6 minus U-3 (BLS via FRED)", "pp", 1, 50,
                    "FRED / BLS (calculated)", ["fred_u6rate", "fred_unrate"],
                    lambda s: _spread(s.get("fred_u6rate") or [], s.get("fred_unrate") or [],
                                      lambda u6, u3: u6 - u3)),
    "dgs2_ff_spread": ("US 2Y Treasury minus Effective Fed Funds spread (Fed H.15 via FRED)", "pp", 2, 6,
                       "FRED / Fed H.15 (calculated)", ["fred_dgs2", "fred_fedfunds"],
                       lambda s: _spread(s.get("fred_dgs2") or [], s.get("fred_fedfunds") or [],
                                         lambda y2, ff: y2 - ff)),
    # Europe fiscal-spillover & core-vs-periphery supplement (T12, Shanghao, daily pick 2026-12-20).
    "it_de_spread_bp": ("Italy minus Germany 10Y yield spread (BTP-Bund, monthly avg)", "bp", 0, 75,
                        "FRED / OECD (calculated)", ["fred_it10y", "fred_de10y"],
                        lambda s: _spread(s.get("fred_it10y") or [], s.get("fred_de10y") or [],
                                          lambda it, de: (it - de) * 100.0)),
    "fez_spy_rs": ("Euro STOXX 50 vs S&P 500 relative strength in USD (FEZ / SPY)", "x", 4, 4,
                   "Yahoo (calculated)", ["yh_fez", "yh_spy"],
                   lambda s: _spread(s.get("yh_fez") or [], s.get("yh_spy") or [],
                                     lambda a, b: a / b if b else float("nan"))),
    "ewg_spy_rs": ("Germany vs S&P 500 relative strength in USD (EWG / SPY)", "x", 4, 4,
                   "Yahoo (calculated)", ["yh_ewg", "yh_spy"],
                   lambda s: _spread(s.get("yh_ewg") or [], s.get("yh_spy") or [],
                                     lambda a, b: a / b if b else float("nan"))),
    # Private credit & BDC stress tab (T29, Shepherd Capital Markets, NOT Shanghao; US listings, USD).
    "bizd_drawdown_pct": ("VanEck BDC Income ETF (BIZD) drawdown from 52w high (%)", "%", 1, 4,
                          "Yahoo (calculated)", ["yh_bizd"], lambda s: _drawdown(s.get("yh_bizd") or [])),
    "arcc_drawdown_pct": ("Ares Capital BDC (ARCC) drawdown from 52w high (%)", "%", 1, 4,
                          "Yahoo (calculated)", ["yh_arcc"], lambda s: _drawdown(s.get("yh_arcc") or [])),
    "obdc_drawdown_pct": ("Blue Owl Capital Corp BDC (OBDC) drawdown from 52w high (%)", "%", 1, 4,
                          "Yahoo (calculated)", ["yh_obdc"], lambda s: _drawdown(s.get("yh_obdc") or [])),
    "bizd_hyg_rs": ("Listed BDCs vs US high-yield bonds relative strength (BIZD / HYG)", "x", 4, 4,
                    "Yahoo (calculated)", ["yh_bizd", "yh_hyg"],
                    lambda s: _spread(s.get("yh_bizd") or [], s.get("yh_hyg") or [],
                                      lambda a, b: a / b if b else float("nan"))),
    "bizd_spy_rs": ("Listed BDCs vs S&P 500 relative strength (BIZD / SPY)", "x", 4, 4,
                    "Yahoo (calculated)", ["yh_bizd", "yh_spy"],
                    lambda s: _spread(s.get("yh_bizd") or [], s.get("yh_spy") or [],
                                      lambda a, b: a / b if b else float("nan"))),
    "owl_drawdown_pct": ("Blue Owl Capital (OWL) drawdown from 52w high (%)", "%", 1, 4,
                         "Yahoo (calculated)", ["yh_owl"], lambda s: _drawdown(s.get("yh_owl") or [])),
    "bx_drawdown_pct": ("Blackstone (BX) drawdown from 52w high (%)", "%", 1, 4,
                        "Yahoo (calculated)", ["yh_bx"], lambda s: _drawdown(s.get("yh_bx") or [])),
    "apo_drawdown_pct": ("Apollo Global Management (APO) drawdown from 52w high (%)", "%", 1, 4,
                         "Yahoo (calculated)", ["yh_apo"], lambda s: _drawdown(s.get("yh_apo") or [])),
    "kkr_drawdown_pct": ("KKR & Co (KKR) drawdown from 52w high (%)", "%", 1, 4,
                         "Yahoo (calculated)", ["yh_kkr"], lambda s: _drawdown(s.get("yh_kkr") or [])),
    "cg_drawdown_pct": ("Carlyle Group (CG) drawdown from 52w high (%)", "%", 1, 4,
                        "Yahoo (calculated)", ["yh_cg"], lambda s: _drawdown(s.get("yh_cg") or [])),
    # US housing freeze, seller price cuts & builder pipeline supplement (T16, ClearValue, NOT Shanghao; US data).
    "us_price_cut_share": ("US share of active listings with price reductions (%)", "%", 1, 75,
                           "FRED / Realtor.com (calculated)", ["fred_price_reduced", "fred_active_listings"],
                           lambda s: _spread(s.get("fred_price_reduced") or [], s.get("fred_active_listings") or [],
                                             lambda r, a: (r / a) * 100.0 if a else float("nan"))),
    "itb_drawdown_pct": ("iShares U.S. Home Construction ETF (ITB) drawdown from 52w high (%)", "%", 1, 4,
                         "Yahoo (calculated)", ["yh_itb"], lambda s: _drawdown(s.get("yh_itb") or [])),
    "xhb_drawdown_pct": ("SPDR S&P Homebuilders ETF (XHB) drawdown from 52w high (%)", "%", 1, 4,
                         "Yahoo (calculated)", ["yh_xhb"], lambda s: _drawdown(s.get("yh_xhb") or [])),
    # AI power & grid bottleneck supplement (T6, Shanghao, daily concept pick 2026-12-23).
    "grid_smh_rs": ("Smart Grid ETF vs Semiconductors ETF relative strength (GRID / SMH)", "x", 4, 4,
                    "Yahoo (calculated)", ["yh_grid", "yh_smh"],
                    lambda s: _spread(s.get("yh_grid") or [], s.get("yh_smh") or [],
                                      lambda a, b: a / b if b else float("nan"))),
    "xlu_smh_rs": ("US Utilities ETF vs Semiconductors ETF relative strength (XLU / SMH)", "x", 4, 4,
                   "Yahoo (calculated)", ["yh_xlu", "yh_smh"],
                   lambda s: _spread(s.get("yh_xlu") or [], s.get("yh_smh") or [],
                                     lambda a, b: a / b if b else float("nan"))),
    "us_elec_cpi_yoy": ("US CPI: Electricity YoY % (FRED CUSR0000SEHF01)", "%", 2, 50,
                        "FRED / BLS (calculated)", ["fred_cpi_elec"],
                        lambda s: yoy_pct_monthly(s.get("fred_cpi_elec") or [])),
    # Market breadth & concentration tab (T30, Shepherd Capital Markets, Not Shanghao, daily concept pick 2026-12-24).
    # Rising RSP/SPY = the average S&P 500 member (equal weight) is gaining on the cap-weighted index, i.e. broader
    # participation; falling = gains concentrated in the largest names. IWM/SPY adds the small-cap participation lens
    # (the second creator's relative-strength template uses IWM / S&P 500 as an example pair).
    "rsp_spy_ratio": ("S&P 500 equal weight vs cap weight (RSP / SPY)", "x", 5, 4,
                      "Yahoo (calculated)", ["yh_rsp", "yh_spy"],
                      lambda s: _spread(s.get("yh_rsp") or [], s.get("yh_spy") or [],
                                        lambda a, b: a / b if b else float("nan"))),
    "iwm_spy_ratio": ("Russell 2000 small caps vs S&P 500 (IWM / SPY)", "x", 5, 4,
                      "Yahoo (calculated)", ["yh_iwm", "yh_spy"],
                      lambda s: _spread(s.get("yh_iwm") or [], s.get("yh_spy") or [],
                                        lambda a, b: a / b if b else float("nan"))),
    # Yen carry trade tab (T31, ClearValue, NOT Shanghao, daily concept pick 2026-12-25).
    # The carry = the interest-rate gap between the target currency (USD) and the funding currency (JPY).
    # A wide gap pays carry traders to borrow yen, sell it and buy US assets (yen weakens); a narrowing gap
    # shrinks that incentive and, with a rising yen, can force an unwind (BIS). Japan MOF dates are Tokyo
    # business days; for each MOF date the latest US yield on or before it is used (ffill_align).
    "us_jp_10y_spread": ("US 10Y minus Japan 10Y yield (carry incentive, long end)", "pp", 2, 5,
                         "Yahoo ^TNX / US Treasury & Japan MOF (calculated)", ["us10y", "mof_jgb10y"],
                         lambda s: _spread(s.get("mof_jgb10y") or [], s.get("us10y") or [],
                                           lambda jp, us: us - jp)),
    "us_jp_2y_spread": ("US 2Y minus Japan 2Y yield (carry incentive, policy-sensitive short end)", "pp", 2, 5,
                        "US Treasury & Japan MOF (calculated)", ["ust_2y", "mof_jgb2y"],
                        lambda s: _spread(s.get("mof_jgb2y") or [], s.get("ust_2y") or [],
                                          lambda jp, us: us - jp)),
    # China deflation, PMI & money-supply pulse tab (T32, Shanghao Jin, daily concept pick 2026-12-26).
    # CPI minus PPI YoY: consumer vs producer price inflation. PPI well above CPI = upstream/cost-driven price gains
    # that are not (yet) reaching consumers; PPI below CPI with both low = weak downstream demand.
    "cn_cpi_ppi_gap": ("China CPI YoY minus PPI YoY", "pp", 1, 80,
                       "Eastmoney / NBS (calculated)", ["em_cn_cpi_yoy", "em_cn_ppi_yoy"],
                       lambda s: _spread(s.get("em_cn_cpi_yoy") or [], s.get("em_cn_ppi_yoy") or [],
                                         lambda cpi, ppi: cpi - ppi)),
    # M1 minus M2 YoY (the "M1-M2 scissors"): Shanghao's test of whether policy money moves "from M2 to M1"
    # (2024-11-12). M1 is money ready to spend; a less negative / rising gap means deposits are being activated.
    # Sign convention here: M1 YoY - M2 YoY (some Chinese commentary uses M2 - M1, the opposite sign).
    "cn_m1_m2_scissors": ("China M1 YoY minus M2 YoY (M1-M2 scissors)", "pp", 1, 80,
                          "Eastmoney / PBOC (calculated)", ["em_cn_m1_yoy", "em_cn_m2_yoy"],
                          lambda s: _spread(s.get("em_cn_m1_yoy") or [], s.get("em_cn_m2_yoy") or [],
                                            lambda m1, m2: m1 - m2)),
    # Core-satellite portfolio tab (T33, Shepherd Capital Markets, Not Shanghao, daily concept pick 2026-12-27).
    # Holdings and weights are read from config/indicators.yaml (core_satellite); dependencies are resolved
    # dynamically below so editing that mapping also changes which base series are collected.
    "cs_portfolio": ("Core-satellite portfolio, buy and hold (SPY 70%, NVDA/TSLA/SOXX 10% each) / 核心卫星组合，买入持有", "100=start", 2, 4, "Yahoo (calculated)", [],
            lambda s, _k="cs_portfolio": core_satellite.output(s, _k)),
    "cs_concentrated": ("Concentrated portfolio, equal-weight NVDA, TSLA, SOXX / 集中组合，NVDA、TSLA、SOXX等权", "100=start", 2, 4, "Yahoo (calculated)", [],
            lambda s, _k="cs_concentrated": core_satellite.output(s, _k)),
    "cs_core_only": ("Core only (SPY) / 仅核心（SPY）", "100=start", 2, 4, "Yahoo (calculated)", [],
            lambda s, _k="cs_core_only": core_satellite.output(s, _k)),
    "cs_weight_core": ("Core weight: SPY / 核心权重：SPY", "%", 2, 4, "Yahoo (calculated)", [],
            lambda s, _k="cs_weight_core": core_satellite.output(s, _k)),
    "cs_weight_sat1": ("Satellite weight: NVDA / 卫星权重：NVDA", "%", 2, 4, "Yahoo (calculated)", [],
            lambda s, _k="cs_weight_sat1": core_satellite.output(s, _k)),
    "cs_weight_sat2": ("Satellite weight: TSLA / 卫星权重：TSLA", "%", 2, 4, "Yahoo (calculated)", [],
            lambda s, _k="cs_weight_sat2": core_satellite.output(s, _k)),
    "cs_weight_sat3": ("Satellite weight: SOXX / 卫星权重：SOXX", "%", 2, 4, "Yahoo (calculated)", [],
            lambda s, _k="cs_weight_sat3": core_satellite.output(s, _k)),
    "cs_portfolio_dd": ("Core-satellite drawdown / 核心卫星组合回撤", "%", 2, 4, "Yahoo (calculated)", [],
            lambda s, _k="cs_portfolio_dd": core_satellite.output(s, _k)),
    "cs_concentrated_dd": ("Concentrated portfolio drawdown / 集中组合回撤", "%", 2, 4, "Yahoo (calculated)", [],
            lambda s, _k="cs_concentrated_dd": core_satellite.output(s, _k)),
    "cs_core_only_dd": ("Core-only drawdown / 仅核心回撤", "%", 2, 4, "Yahoo (calculated)", [],
            lambda s, _k="cs_core_only_dd": core_satellite.output(s, _k)),
    # Managed renminbi & reserve defence tab (T35, Shanghao, daily concept pick 2027-01-02).
    # Year-over-year % change, matched by calendar month. Reserve values also move with exchange rates
    # and, for gold, with the gold price; a change is not by itself proof of intervention.
    "cn_fx_reserves_yoy": ("China FX reserves, 12-month change / 中国外汇储备同比", "%", 2, 80,
                          "Eastmoney / PBOC (calculated)", ["em_cn_fx_reserves"],
                          lambda s: yoy_pct_monthly(s.get("em_cn_fx_reserves") or [])),
    "cn_gold_reserves_yoy": ("China gold reserves market value, 12-month change / 中国黄金储备市值同比", "%", 2, 80,
                             "Eastmoney / PBOC (calculated)", ["em_cn_gold_reserves_usd"],
                             lambda s: yoy_pct_monthly(s.get("em_cn_gold_reserves_usd") or [])),
    # US margin debt & deleveraging tab (T34, ClearValue, NOT Shanghao, daily concept pick 2026-12-28).
    # Mapping and calculation settings: config/indicators.yaml (margin_debt).
    "margin_debt_yoy": ("US margin debt, 12-month change / 美国融资余额同比", "%", 2, 100, "FINRA (calculated)", [],
            lambda s, _k="margin_debt_yoy": margin_debt.output(s, _k)),
    "margin_equity_yoy": ("S&P 500 month-end, 12-month change / 标普500月末同比", "%", 2, 100, "FINRA & Yahoo (calculated)", [],
            lambda s, _k="margin_equity_yoy": margin_debt.output(s, _k)),
    "margin_growth_gap": ("Margin debt growth minus S&P 500 growth / 融资余额增速减标普500增速", "pp", 2, 100, "FINRA & Yahoo (calculated)", [],
            lambda s, _k="margin_growth_gap": margin_debt.output(s, _k)),
    "margin_debt_dd": ("US margin debt vs highest prior month-end / 美国融资余额距历史月末高点", "%", 2, 100, "FINRA (calculated)", [],
            lambda s, _k="margin_debt_dd": margin_debt.output(s, _k)),
    "margin_debt_credit_ratio": ("US margin debt / total free credit balances / 美国融资余额与自由贷方余额之比", "x", 2, 100, "FINRA (calculated)", [],
            lambda s, _k="margin_debt_credit_ratio": margin_debt.output(s, _k)),
}


def deps_for(metric: str) -> list:
    if metric in margin_debt.OUTPUTS:
        return margin_debt.dependencies(metric)
    if metric in core_satellite.OUTPUTS:
        return core_satellite.dependencies()
    if metric in DERIVED:
        return list(DERIVED[metric][5])
    return [metric]


def compute_derived(base: dict, only=None, config_dir=None) -> dict:
    token = core_satellite.config_dir_override.set(config_dir) if config_dir is not None else None
    mtoken = margin_debt.config_dir_override.set(config_dir) if config_dir is not None else None
    try:
        return _compute_derived(base, only)
    finally:
        if token is not None:
            core_satellite.config_dir_override.reset(token)
        if mtoken is not None:
            margin_debt.config_dir_override.reset(mtoken)


def _compute_derived(base: dict, only=None) -> dict:
    out = dict(base)
    cs_deps = None
    for sid, (_l, _u, _d, _st, _src, deps, fn) in DERIVED.items():
        if only and sid not in only:
            continue
        if sid in core_satellite.OUTPUTS:
            if cs_deps is None:
                cs_deps = core_satellite.dependencies()
            deps = cs_deps
            # If the configuration is broken, still let the entry point log the error when T33 inputs exist.
            if not deps:
                # dependencies() already logged the configuration error; leave T33 empty.
                continue
        if sid in margin_debt.OUTPUTS:
            deps = margin_debt.dependencies(sid)
            if not deps:
                continue  # dependencies() logged the configuration error
        if any(base.get(d) for d in deps):
            try:
                res = [(d, v) for d, v in fn(base) if v == v]  # drop NaN
            except Exception:
                res = []
            if res:
                out[sid] = res
    return out


def derived_meta(config_dir=None) -> dict:
    token = core_satellite.config_dir_override.set(config_dir) if config_dir is not None else None
    mtoken = margin_debt.config_dir_override.set(config_dir) if config_dir is not None else None
    try:
        cs_deps = core_satellite.dependencies()

        def deps_of(sid, deps):
            if sid in core_satellite.OUTPUTS:
                return list(cs_deps)
            if sid in margin_debt.OUTPUTS:
                return margin_debt.dependencies(sid)
            return deps

        return {sid: dict(id=sid, label=lab, unit=unit, decimals=dec, stale_days=st, source=src, group="derived",
                          derived=True, deps=deps_of(sid, deps))
                for sid, (lab, unit, dec, st, src, deps, _f) in DERIVED.items()}
    finally:
        if token is not None:
            core_satellite.config_dir_override.reset(token)
        if mtoken is not None:
            margin_debt.config_dir_override.reset(mtoken)
