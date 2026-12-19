# US labor slack & Fed rate-path pricing (ClearValue, not Shanghao; US data)
# 美国劳动力松弛与市场加息定价（ClearValue，非Shanghao；美国数据）

[← README](../README.md)

## Key logic / 核心逻辑

ClearValue (Not Shanghao; English personal-finance and investing channel) flags two linked US macro signals in his December 2026 videos: (1) headline U-3 unemployment (UNRATE) can fall even while payrolls lose jobs when discouraged workers stop looking and leave the labor force, making the Fed view the jobs market as stronger than it is; (2) comparing current Fed funds against market rate-path expectations tracks whether markets are still pricing 2027 hikes or turning toward a Fed pivot / peak rates. Industry best practice pairs headline U-3 with labor force participation (CIVPART), prime-age 25-54 EPOP (LNS12300060, which strips out baby-boomer retirement drift), and broad underemployment U-6 (plus U-6 minus U-3), and uses the daily 2Y Treasury minus Effective Fed Funds spread (DGS2 - DFF) as a free institutional proxy for CME FedWatch. All series are US data, not Canadian.

ClearValue（非Shanghao；英文个人理财与投资频道）在2026年12月视频中提出两个相互关联的美国宏观信号：（1）当灰心求职者退出劳动力市场时，即使非农就业减少，口径U-3失业率（UNRATE）也可能下降，导致美联储高估就业韧性；（2）将当前联邦基金利率与市场利率路径预期对比，可跟踪市场仍在定价2027年继续加息，还是转向峰值利率/美联储转向（pivot）。行业通行做法是将U-3与劳动参与率（CIVPART）、25-54岁黄金年龄就业人口比（LNS12300060，剔除婴儿潮退休趋势）及广义失业率U-6（及U-6减U-3楔子）结合观察，并用日频2年期美债减有效联邦基金利率利差（DGS2 - DFF）作为CME FedWatch的免费机构替代指标。以上均为美国数据，非加拿大数据。

## On the dashboard / 看板上的处理

New tab T28 (ClearValue · not Shanghao; US data, not Canadian; all need FRED_API_KEY): CIVPART & prime-age 25-54 EPOP (Nov 2026: 61.8% & 80.7%), U-6 vs U-3 (7.5% vs 4.0%), U-6 minus U-3 wedge (+3.5 pp), and DGS2 minus Effective Fed Funds (+0.67 pp on 2026-12-17, with 0.00 pp as a reference line). No automated alerts set (Q62, Q63).

新标签页T28（ClearValue · 非Shanghao；美国数据，非加拿大；均需FRED_API_KEY）：劳动参与率与25-54岁就业人口比（2026年11月：61.8%与80.7%）、U-6对比U-3（7.5%对比4.0%）、U-6减U-3楔子（+3.5个百分点），以及2年期美债减有效联邦基金利率利差（2026年12月17日：+0.67个百分点，0.00个百分点为参考线）。不设自动预警（Q62、Q63）。

## His thresholds / 他的阈值

| Card | Level / 数值 | What it is / 含义 | As of / 日期 |
|---|---|---|---|
| us_lfpr_epop | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| us_u6_underemp | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| us_u6_u3_wedge | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| us_2y_ff_spread | 0.0 pp | 0.00 pp reference line (above = bond market pricing net hikes; below = net cuts / pivot; NOT an alert) *(not his / 非他所说)* | 2026-12-19 |
| us_2y_ff_spread | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |

## Citations / 出处

Auto-transcribed (Whisper) speech; wording may be garbled and timestamps are approximate. 语音为自动转写，措辞可能有误，时间戳为近似值。

### us_lfpr_epop - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Jobs Report： The Fed is About to Make a Bad Situation Worse.srt (ClearValue) · 00:01:53 (no public link / 无公开链接)
  - EN: “even though they overcompensate, the jobs added in September and October by 78,000 jobs, and we lost jobs in November, the unemployment rates fell from 4.1% to 4.0%. ... If you give up, like you can't find a job, then you are no longer considered part of the workforce. And if you're no longer considered part of the workforce, then you are technically no longer unemployed.”
- Jobs Report： The Fed is About to Make a Bad Situation Worse.srt (ClearValue) · 00:02:57 (no public link / 无公开链接)
  - EN: “Why is the labor market clouding the picture for the Federal Reserve? It's because the most important data point for the Federal Reserve is the rate of unemployment. ... So despite the fact that the labor market is deteriorating, the Federal Reserve, they look at the rate of unemployment and they say, wow, the unemployment rate is falling.”

### us_u6_underemp - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Jobs Report： The Fed is About to Make a Bad Situation Worse.srt (ClearValue) · 00:01:53 (no public link / 无公开链接)
  - EN: “How does the unemployment rates go down when the labor market is losing jobs? ... If you give up, like you can't find a job, then you are no longer considered part of the workforce.”

### us_u6_u3_wedge - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Jobs Report： The Fed is About to Make a Bad Situation Worse.srt (ClearValue) · 00:02:57 (no public link / 无公开链接)
  - EN: “despite the fact that the labor market is deteriorating, the Federal Reserve, they look at the rate of unemployment and they say, wow, the unemployment rate is falling. The labor market is solid.”

### us_2y_ff_spread - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Fed Warns of Higher Interest Rates in 2027.srt (ClearValue) · 00:04:37 (no public link / 无公开链接)
  - EN: “Now according to market odds, there is now a 73.5% chance that the Federal Reserve raises interest rates by 0.25%, which would take us up to 4.5% at that January meeting.”
- Fed Warns of Higher Interest Rates in 2027.srt (ClearValue) · 00:07:08 (no public link / 无公开链接)
  - EN: “So if you really think about it, the market expectation is that the Federal Reserve will be able to get interest rates to about 4.5% to 4.75%. ... So the market expectation is actually aligning with what the Federal Reserve is projecting.”
- Fed Warns of Higher Interest Rates in 2027.srt (ClearValue) · 00:08:34 (no public link / 无公开链接)
  - EN: “I just want to conclude by saying that it is my belief that we are near the peak interest rates in this hiking cycle.”

---
Not investment advice. Generated by tools/gen_core_docs.py from config/cards.yaml / 非投资建议，由 tools/gen_core_docs.py 根据 config/cards.yaml 生成。
