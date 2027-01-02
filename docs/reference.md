# Reference (full notes) / 完整参考

Short overview and core points: [../README.md](../README.md). This page is the former long README.

# Shanghao dashboard

A self-hosted, real-time-ish market dashboard that turns the topics covered in the weekly Chinese-language market
overviews of YouTube channel **@shanghaojin** into live indicators with free public data. Each indicator links to
what he said about it (from the video transcripts), newest episode first.

> **Not investment advice.** The dashboard shows indicators and what a commentator said. It never produces buy/sell
> signals. Transcript snippets are *auto-transcribed speech* and can contain errors.

```
docker compose up -d        # then open http://localhost:8080
```

## Quick start

```bash
cp .env.example .env        # optional: add FRED_API_KEY (free), set TRANSCRIPTS_HOST_PATH
docker compose up -d
```

* UI: <http://localhost:8080> (`WEB_PORT`, `BIND_ADDR` in `.env`; there is **no login** - keep `BIND_ADDR=127.0.0.1` unless
  you are on a trusted network).
* JSON endpoints: `/api/health`, `/api/panels`, `/api/alerts`, `/api/alerts/history`, `/api/view/<indicator>`, `/api/stance`, `/api/notes`, `/api/sources`.
* Without a `FRED_API_KEY` the FRED panels (credit spreads, jobs, CPI, Fed balance sheet) show **"add FRED key"**; every
  other panel works. Get a free key at <https://fred.stlouisfed.org/docs/api/api_key.html>. Nothing is registered for you.

## What is in it

| Tab | Topic | Main indicators |
|---|---|---|
| Liquidity & rates | T1 | US 10Y/30Y (live + Treasury), 10Y-2Y, **10Y term premium (FRED)**, **Brent vs 10Y (rebased)**, MOVE (rate-vol proxy), SOFR + p99 spread, TGA, Fed assets / RRP / NFCI (FRED) |
| Credit & funding | T2 | HY / CCC / IG OAS (FRED), dollar index, CoreWeave as an AI-credit proxy |
| Fed & labor | T3 | Fed funds, unemployment, payroll change, wages, CPI / core CPI YoY, **US CPI Shelter / Rent / OER YoY** (all FRED; US data, not Canadian; Shanghao S8; alert TBD Q50) |
| Positioning, flows & valuation | T4/T5 | VIX, VIX3M, term-structure ratio, SKEW, SPX gamma *estimate*, put/call OI, S&P drawdown, CFTC leveraged-fund / asset-manager positions, forward P/E (manual) |
| AI & semiconductors | T6 | Semis basket, hyperscalers, software vs semis (rebased), capex figures (manual) ; AI power bottleneck basket (Yahoo GEV, BE, GRID, XLU, rebased 100), power-vs-semis relative strength (GRID/SMH & XLU/SMH, rebased 100), and US electricity CPI YoY vs headline CPI YoY (FRED CUSR0000SEHF01, needs FRED_API_KEY, US data not Canadian) (Shanghao daily pick 2026-12-23; alerts TBD Q70-Q71) |
| Gold & real rates | T11 | Gold futures, **10Y TIPS real yield (FRED DFII10)**, gold vs real-yield rolling correlation, gold/silver ratio (concepts from the second creator, Not Shanghao); **GDX gold miners ETF and GDX / gold futures ratio** (second creator, Not Shanghao; level not comparable with his chart; alert TBD Q43; daily concept pick 2026-12-18) |
| Europe: sovereign spreads, Euro & Europe vs US | T12 | France 10Y, Germany 10Y, Italy 10Y (OECD monthly averages, FRED), France-Germany (OAT-Bund) & Italy-Germany (BTP-Bund) spreads in bp, EUR/USD spot, and Europe/Germany vs S&P 500 relative strength in USD (FEZ/SPY, EWG/SPY) (Shanghao; daily concept picks 2026-12-16 & 2026-12-20; alerts TBD Q25, Q64, Q65) |
| Stocks vs bonds | T13 | Rolling 60-day correlation of S&P 500 daily returns with a 10Y bond-price proxy (−Δ10Y yield), S&P 500, US 10Y (ClearValue's 60/40 question, Not Shanghao; zero = reference marker, alert TBD Q26; daily concept pick 2026-12-17) |
| US consumer health | T14 | US personal saving rate (FRED PSAVERT), nominal vs real PCE YoY and inflation wedge (FRED PCE, PCEC96), credit-card delinquency rate (FRED DRCCLACBS, quarterly) (ClearValue Round 1 C4, Not Shanghao; US data, not Canadian; alerts TBD Q28-Q30; all need FRED_API_KEY) |
| US fiscal & debt service | T15 | Gross federal debt / GDP (FRED GFDEGDQ188S, quarterly), federal surplus/deficit / GDP (FRED FYFSGDA188S, fiscal year), federal interest payments (FRED A091RC1Q027SBEA, quarterly SAAR), interest as % of federal current receipts (A091RC1Q027SBEA / FGRECPT) (ClearValue Round 2 C2, Not Shanghao; US data, not Canadian; alerts TBD Q31-Q33; all need FRED_API_KEY) |
| US housing & mortgage | T16 | 30Y fixed mortgage rate (FRED MORTGAGE30US, weekly), mortgage minus 10Y Treasury spread (MORTGAGE30US - DGS10), Case-Shiller national home price YoY (FRED CSUSHPINSA), months' supply of new houses (FRED MSACSR), median days on market (FRED MEDDAYONMARUS), price-reduced listing share (PRIREDCOUUS/ACTLISCOUUS), housing starts & building permits (FRED HOUST & PERMIT), and homebuilder ETFs 52w drawdown (Yahoo ITB & XHB, no API key) (ClearValue, Not Shanghao; US data, not Canadian; alerts TBD Q34-Q36, Q68-Q69; FRED cards need FRED_API_KEY) |
| Midterm-year S&P 500 pattern | T17 | S&P 500 level (Yahoo ^GSPC, daily), calendar-year YTD return % (vs previous year-end close), drawdown % from the calendar-year running peak (ClearValue Round 4 C5, Not Shanghao; US equity seasonality; alerts TBD Q37-Q39; no API key; ~2y Yahoo history) |
| Silver & oil: crash & inflation hedges? | T18 | Silver futures price (Yahoo SI=F), gold/oil ratio (GC=F / BZ=F, barrels of Brent per oz), silver & gold vs S&P 500 and Brent vs S&P 500 rolling 60-day correlation of daily % returns (ClearValue Round 5 C6, Not Shanghao; alerts TBD Q40-Q42; no API key; ~2y Yahoo history) |
| China property & local debt | T19 | China real residential property prices & YoY (FRED/BIS QCNR628BIS), private/corporate(incl. LGFV)/household credit % of GDP (QCNPAM770A, QCNNAM770A, QCNHAM770A; quarterly, need FRED_API_KEY; Shanghao S3; alerts TBD Q45-Q46) |
| Hong Kong, China ADRs & A-shares | T20 | Hang Seng (^HSI), Hang Seng TECH ETF (3033.HK), KWEB, Shanghai Composite (000001.SS), CSI 300 ETF (510300.SS, National Team proxy), ASHR (Yahoo unofficial; Shanghao S4 & S5; alerts TBD Q47-Q48) |
| US banks & financials | T21 | XLF, KRE, KRE/XLF ratio (Yahoo unofficial; US equities, not Canadian; Shanghao S7; alert TBD Q49) |
| Oil × CPI danger zone | T22 | Brent spot YoY % (FRED DCOILBRENTEU), US CPI YoY % (FRED CPIAUCSL; US data, not Canadian), Nasdaq-100 (^NDX) (Shepherd M1, Not Shanghao; alert TBD Q51) |
| US crude days of supply | T23 | Commercial & total (incl. SPR) crude days of supply, commercial stocks (WCESTUS1), SPR (WCSSTUS1), refinery inputs (WCRRIUS2) (US EIA weekly, no key; US data, not Canadian; Shepherd M2, Not Shanghao; alert TBD Q52) |
| Uranium & copper miners | T24 | CCJ 200DMA Z-score, U.UN vs CCJ drawdown, HG=F vs COPX drawdown, IVN.TO/HG=F ratio, FCX vs $29-$36 band (Yahoo unofficial; Shepherd, Not Shanghao; alerts TBD Q53-Q54) |
| Energy positioning & sector rotation | T25 | WTI Managed Money net COT (CFTC Disagg weekly), XEG.TO (Canada) & XLE (US) 60d oil beta vs WTI, XLF/SPY, XLE/SPY, GLD/SPY relative strength; **XLK/SPY tech relative strength and 60/200-day MA cross spread of the RS ratios** (Shepherd M6, Not Shanghao; alerts TBD Q55-Q56, Q58); **XEG.TO / XLE Canada vs US energy price ratio, raw and USD-converted** (Shepherd M9, Not Shanghao; alert TBD Q59); **rolling 60d oil beta vs WTI for Canadian holdings XEG.TO, ZEO.TO, ZUT.TO, PPLN.TO, U.UN** (Shepherd M11, Not Shanghao; alert TBD Q60) |
| 200-day MA distance & Z-score | T26 | Gold futures & GDX Z-score and % distance from 200DMA, CCJ & U.UN Z-score, WTI / XLE (US) / XEG.TO (Canada) Z-score (Yahoo unofficial, 2y history; Shepherd M5, Not Shanghao; alert TBD Q57) |
| Volume vs 21-day average | T27 | NVDA, and gold miners AEM, GFI, KGC, WPM, FNV, PAAS: daily volume / 21-day average volume (volume proxy, not turnover; Yahoo unofficial; US listings; Shepherd M7, Not Shanghao; alert TBD Q61) |
| US labor slack & Fed rate-path pricing | T28 | CIVPART & prime-age 25-54 EPOP (LNS12300060), U-6 vs U-3 (U6RATE/UNRATE), U-6 minus U-3 slack wedge, and 2Y Treasury minus Effective Fed Funds spread (DGS2 - DFF) (ClearValue, Not Shanghao; US data, not Canadian; alerts TBD Q62-Q63; all need FRED_API_KEY) |
| Private credit & BDC stress | T29 | Listed BDC 52w drawdowns (BIZD, ARCC, OBDC), BIZD/HYG & BIZD/SPY relative strength, alt-manager 52w drawdowns (OWL, BX, APO, KKR, CG; Yahoo unofficial), and US commercial bank loans to NDFIs (Fed H.8 via FRED LNFACBM027NBOG, needs FRED_API_KEY) (Shepherd Capital Markets, Not Shanghao; US data, not Canadian; alerts TBD Q66-Q67) |
| Market breadth & concentration | T30 | RSP (equal-weight S&P 500), SPY (cap-weight) & IWM (small caps) rebased to 100; RSP/SPY and IWM/SPY ratios (Yahoo unofficial, 2y history; free daily proxy because constituent-level breadth has no reliable free daily feed) (Shepherd Capital Markets, Not Shanghao; US ETFs, USD, not Canadian; alert TBD Q72) |
| Yen carry trade: US-Japan rate gap, USD/JPY & Japan's Treasury holdings | T31 | US 10Y minus Japan 10Y yield gap and US 2Y minus Japan 2Y gap (Yahoo ^TNX / US Treasury & Japan MOF daily JGB yields); USD/JPY & Nikkei 225 rebased to 100 (Yahoo); Japan's holdings of US Treasury securities (TIC Table 5, monthly) (ClearValue, Not Shanghao; US & Japan data, not Canadian; alerts TBD Q73-Q74) |
| China deflation, PMI & money-supply pulse | T32 | China CPI YoY, PPI YoY & CPI-PPI gap; NBS manufacturing & non-manufacturing PMI (50 = expansion/contraction line); M1 YoY, M2 YoY & M1-M2 scissors (Eastmoney data centre republishing NBS/PBOC, monthly, no key) (Shanghao; alerts TBD Q75-Q76) |
| Core-satellite portfolios & weight drift | T33 | Illustrative buy-and-hold core-satellite portfolio (SPY 70%, NVDA/TSLA/SOXX 10% each), equal-weight concentrated satellites and SPY only; rolling one-year performance, weight drift and drawdown (Yahoo unofficial, no key; mapping in config/indicators.yaml core_satellite) (Shepherd Capital Markets, Not Shanghao; US securities, USD, not Canadian; alerts TBD Q77; rebalancing simulation Q78) |
| US margin debt & deleveraging | T34 | FINRA margin debt & free credit balances; year-over-year margin debt vs S&P 500 and their gap; decline from peak; debt / free credit (FINRA monthly workbook & Yahoo, no key; mapping in config/indicators.yaml margin_debt) (ClearValue, Not Shanghao; US data, not Canadian; alerts TBD Q79-Q80) |
| Managed renminbi & reserve defence | T35 | USD/CNY (ECB reference rate via Frankfurter); China official FX reserves and gold reserves at market value, and their 12-month changes (Eastmoney republishing PBOC, monthly, no key) (Shanghao; alerts TBD Q81-Q82) |
| Tariffs, energy, Japan & crypto | T7-T10 | Brent, ULSD-Brent crack, nat gas, USD/JPY, Nikkei, Japan 10Y, yen COT, Bitcoin, USD/CNY |
| Shanghao stance | all | Curated summary (`config/stance.yaml`): latest stance, what would change his mind, levels he has cited, timeline of calls 2024-05 → 2026-11, his framework - every item linked to its episode |
| Shanghao view | all | Per indicator: his latest dated statements with `youtu.be/<id>?t=<sec>` links (links to the video start for untimed transcripts) |
| Open questions | - | Thresholds/rules the transcripts leave unclear (shown as "threshold TBD" on the cards), proposed-but-not-built indicators, per-card transcript coverage |
| Notes feed | non-data topics | Politics, AI financing, power/supply chain, Intel foundry... newest first, each labelled by basis |
| Alerts | - | Current rule status, thresholds, history |
| Sources | - | Per-source status, age, errors |

Every card shows a **stale badge** (latest observation older than expected) and its source. Data panels poll every 60 s;
the backend refreshes each source on its own cadence.

## Data sources (all free, public)

| Source | Used for | Key? | Backend refresh |
|---|---|---|---|
| Yahoo Finance chart endpoint (**unofficial**, can break/rate-limit) | indices, yields, FX, futures, stocks, BTC | no | 10 min |
| Cboe CSV (`cdn.cboe.com`) | VIX/VIX3M official closes, SKEW | no | 3 h |
| Cboe delayed SPX option chain | gamma exposure *estimate*, put/call OI | no | 20 min |
| US Treasury yield-curve XML | 3M-30Y par yields | no | 1 h |
| FiscalData (Daily Treasury Statement) | TGA balance | no | 6 h |
| NY Fed markets API | SOFR + percentiles | no | 1 h |
| CFTC TFF weekly file | leveraged funds / asset managers net (ES, NQ, UST10Y, JPY, BTC) | no | 6 h (weekly data) |
| Frankfurter (ECB reference) | USD/JPY, CNY, CAD, EUR | no | 6 h |
| CoinGecko | Bitcoin | no | 10 min |
| FRED API | spreads, labour, CPI, Fed balance sheet, Japan 10Y | **free key** | 3 h |

Things he discusses that have **no free live source** (shown as notes / manual inputs instead): swaption and 6m10y
swap vol, CDS, CTA dollar flows, prime-broker positioning, Fed-funds-futures hike pricing (CME FedWatch), forward P/E,
DRAM spot prices, power-queue statistics, hyperscaler capex guidance. Use `config/manual_inputs.yaml` for numbers you
want on the dashboard.

**Gamma estimate caveat:** `net_gex` assumes dealers are long calls / short puts and sums gamma x open interest for
options expiring within 45 days. It is a rough indicator, not a measurement of dealer positioning.

## Card explanations ("What this means")

Every card has a collapsible **What this means** block (tick **explain all cards** in the header, or open the page with
`?explain=1`): what it measures, how to read it, Shanghao's view in English, bullish/bearish direction, thresholds, and
citations (episode date + approximate `hh:mm:ss` + Google Drive transcript file name, with a `youtu.be/<id>?t=<sec>` link when
the episode id is in `config/videos.csv`).

* **One editable file:** `config/cards.yaml` (keys = chart ids in `backend/app/panels.py`). Served at `/api/cards` and merged into
  `/api/panels`; no component hardcodes any indicator text, level or direction. The header of the file documents every field.
* **No guessing:** a threshold with `value: null` is rendered as **"threshold TBD"** and listed under `open_questions:` (shown in the
  **Open questions** tab). Cards the transcripts never discuss say "not discussed in the transcripts".
* `backend/tests/test_cards.py` fails if a chart has no entry, a stated threshold lacks an `as_of` date, a covered card has no
  citation, or a citation date is not a known episode.
* Built from the 91 transcripts in the Drive folder (2024-05-28 .. 2026-12-08). Two of them (2026-12-01, 2026-12-08) are not yet in
  `videos.csv`, so their citations have no video link (open question Q14). Transcripts are not stored in this repo.
* **New cards from the review:** *10Y term premium* (NY Fed ACM via FRED `THREEFYTP10`, needs the free `FRED_API_KEY`) and *Brent vs US 10Y
  (rebased)*. Indicators he stresses that have no free source are listed as proposals in `cards.yaml` (`proposals:`).

## The "Shanghao view" and transcripts

The backend reads `<video_id>.txt` files from the folder mounted at `/data/transcripts`. Two line formats are accepted:
`[seconds] text` (timed; snippets deep-link to `?t=<sec>`) and plain `text` lines (untimed, e.g. a Whisper text export;
snippets link to the video start and show a *no timestamp* badge). Lines starting with `#` are comments. The folder is mounted
read-only (set `TRANSCRIPTS_HOST_PATH`). **A fresh clone has no transcripts, so the Shanghao view stays empty until you point `TRANSCRIPTS_HOST_PATH` at a folder of `<video_id>.txt` files** (they are not in this repo). It rescans every `TRANSCRIPT_SCAN_MINUTES` (default 5) by modification time, so
transcripts that arrive later appear without a restart. The header chip shows `transcripts x/90`.

* `config/videos.csv` maps video id -> real upload date and title (titles contain typos, e.g. "2026年12月30日" was
  uploaded 2025-12-30). Add rows for new episodes.
* `config/indicators.yaml` lists, per indicator, the keyword regexes used to find relevant passages, including common
  ASR mis-hearings ("compressorly" for convexity). Edit and `POST /api/alerts/reload` (or restart).
* Results are ordered **newest episode first**, at most 2 passages per episode, labelled *auto-transcribed (ASR)*.
* **Importing a combined Whisper export.** `tools/import_transcripts_md.py all_transcripts.md --out <transcripts dir>`
  splits a markdown file with one `## <video title>` section per episode into `<video_id>.txt` files, matching titles to
  `videos.csv` (whitespace-insensitive; duplicate titles are resolved by text overlap with an existing timed transcript or
  with `--assign "<title>=<id>"`). By default it only fills missing ids; `--replace` overwrites (large-v3 text is more
  accurate but loses the `?t=` deep links). It prints a JSON summary (written / skipped / unmatched / ambiguous).
* `config/stance.yaml` is a hand-curated summary of the full transcript set (89 of 90 episodes as of 2026-11-10; the
  2026-04-21 upload `WOmqPSy7Bbw` was missing from the export because it shares a title with `PweaTXhs-aU`). Update it
  when new episodes arrive; every item must cite an episode id from `videos.csv` (a test checks this).
* The repository does **not** contain transcripts, audio or database files (`.gitignore`). `tools/transcribe.py`
  (optional, needs `faster-whisper` + ffmpeg) produces the expected format from audio; YouTube captions do not exist
  for this channel, so a local ASR pass is the only source.

## Alerts

`config/alerts.yaml` defines threshold rules (`kind`: `level`, `change_abs`, `change_pct`; `window_days` for changes;
`basis`: **"his stated level"** vs **"heuristic"**; per-rule `cooldown_hours`; `enabled: false` to disable).

* App: evaluated after every refresh. `GET /api/alerts` (all rules + current status), `GET /api/alerts/history`,
  `POST /api/alerts/reload`. The *Alerts* tab shows rule status and history. A rule re-alerts only after its cooldown.
* **Standalone script** (Python standard library only, public data only, same adapters and evaluator; written for 3.9+, verified on 3.13 only):

  ```bash
  python3 tools/check_alerts.py --state ~/.shanghao_alerts_state.json      # prints JSON
  FRED_API_KEY=... python3 tools/check_alerts.py --all                      # include FRED rules and every rule's status
  ```

  Output keys: `triggered` (new alerts, each with `id, metric, value, threshold, as_of, source, stale, message, basis,
  severity`), `ongoing` (still breached, within cooldown), `unavailable`, `source_errors`, `sources_without_key`.
  `--state` makes a scheduled run report each breach once per cooldown instead of every run.
* Default thresholds and their basis are listed in `config/alerts.yaml` (comments explain each). Rules marked
  *his stated level* cite the episode where he gave the figure (e.g. `unrate_ge_4_6`: unemployment 4.6-4.7% =
  valuations too high, 2025-07-02). `us10y_ge_4_6` (2026-05-19) ships **disabled**: he tied it to rising rate vol and
  later called ~4.75% over-pessimistic, so the bare level would alert constantly.

## Layout

```
backend/app        FastAPI app, APScheduler jobs, SQLite, adapters (sources/), derived series, alert evaluator
config/            alerts.yaml, cards.yaml, indicators.yaml, notes.yaml, manual_inputs.yaml, stance.yaml, videos.csv   (bind-mounted, editable)
frontend/          React + Vite + ECharts, served by nginx in Docker (nginx proxies /api to the backend)
tools/             check_alerts.py (standalone), transcribe.py (optional), import_transcripts_md.py (Whisper markdown -> <id>.txt)
```

## Develop and test

```bash
python3 -m venv .venv && .venv/bin/pip install -r backend/requirements-dev.txt
cd backend && ../.venv/bin/python -m pytest -q          # offline tests, recorded fixtures, no network
CONFIG_DIR=../config DATA_DIR=/tmp/shdata TRANSCRIPTS_DIR=../transcripts ../.venv/bin/uvicorn app.main:app --port 8000
cd ../frontend && npm install && npm run dev            # http://localhost:5173 (proxies /api to :8000)
```

Environment: `CONFIG_DIR`, `DATA_DIR`, `TRANSCRIPTS_DIR`, `FRED_API_KEY`, `SCHEDULER=0` (disable background jobs),
`GROUPS=yahoo,cboe_vol` (limit sources), `REFRESH_SCALE`, `YAHOO_PAUSE_S`.

## Known limits

* Yahoo's endpoint is undocumented; if it breaks, the affected cards go stale and the Sources tab shows the error.
* Free sources are delayed (typically 15 min) or end-of-day; this is not a trading terminal.
* Transcripts are machine-generated: English finance terms are often garbled, so keyword matching misses some passages.
* No authentication. Do not expose it to the internet.
