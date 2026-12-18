# Midterm-year S&P 500 pattern: YTD path and intra-year drawdown (ClearValue, not Shanghao)
# 中期选举年标普走势：年内涨跌与回撤（ClearValue，非Shanghao）

[← README](../README.md)

## Key logic / 核心逻辑

ClearValue Round 4 (C5), from ClearValue (English personal-finance and investing channel, NOT Shanghao). ClearValue places 2026 as the US midterm-election year (election on 2026-11-03), 2027 as the pre-election year and 2028 as the presidential-election year. Over the past 98 years (using the S&P 90 before the S&P 500 existed in 1957) he says the midterm year was historically the worst-performing year of the four-year cycle: average return 7.1%, median 5%, positive 58.3% of the time vs 73.5% for any year; the pre-election year was the best (average 17.8%, median 22.5%, positive 91.7%). In a second video he says that since 1950 the S&P 500 was higher 12 months after the midterms in 19 of 19 cases, averaging +15.4% vs a 9.7% average annual return (price returns, no dividends), but only 84% of the time over all of US market history. He warns that past performance does not guarantee future results, that about 24 four-year cycles is a limited sample, and that black-swan events override the cycle. Industry sources: Capital Group finds an average 4.7% S&P 500 price return in midterm years since 1931 vs 9.5% in other years, and an average 15.1% one-year return after midterms since 1950; LPL Research says midterm years averaged roughly five percentage points less than the other three years; Oppenheimer says midterm years have the largest average intra-year S&P 500 decline of the cycle, roughly 16% since World War II, and that a double-digit decline at some point in a midterm year has historically been the norm (lows are known only in hindsight; averages over roughly two dozen cycles). US equity seasonality: Canadian investors holding US equities, for example via S&P 500 ETFs, are still exposed to US market cycles, while Canadian federal elections do not follow the US fixed 4-year calendar. Shanghao does not discuss the midterm-year pattern as a rule; on 2026-01-20 he called 2026, a midterm year, a volatile bull market, cited here as context only.

ClearValue 第四轮（C5），来自 ClearValue（英文个人理财与投资频道，不是 Shanghao）。ClearValue 把2026年定为美国中期选举年（选举日2026-11-03），2027年为大选前一年，2028年为总统大选年。他说过去98年（1957年标普500诞生前使用标普90指数）中期选举年在四年周期中历史上表现最差：平均回报7.1%，中位数5%，上涨概率58.3%，而任意年份为73.5%；大选前一年表现最好（平均17.8%，中位数22.5%，上涨概率91.7%）。在另一视频中他说自1950年以来，中期选举后12个月标普500在19次中19次上涨，平均+15.4%，而年均回报为9.7%（价格回报，不含股息），但纵观美国股市全部历史仅为84%。他提醒：过去的表现不保证未来结果，约24个四年周期样本有限，黑天鹅事件会盖过周期规律。行业来源：Capital Group 发现自1931年以来中期选举年标普500平均价格回报为4.7%，其他年份为9.5%；自1950年以来中期选举后一年平均回报15.1%。LPL Research 称中期选举年平均回报比周期中其他三年低约5个百分点。Oppenheimer 称中期选举年是周期中标普500年内平均跌幅最大的一年，二战以来约16%，且中期选举年内出现两位数下跌历来是常态而非例外（低点只能事后确认；样本约二十多个周期）。这是美国股市季节性：通过标普500 ETF等持有美股的加拿大投资者同样受美国市场周期影响，而加拿大联邦大选并不遵循美国固定的四年周期。Shanghao 没有把中期选举年规律当作规则讨论；他在2026-01-20称2026这个中期选举年是“波动的牛市”，此处仅作背景引用。

## On the dashboard / 看板上的处理

New 'Midterm-year S&P 500 pattern' tab (T17), labelled as US equity seasonality: the S&P 500 level (Yahoo ^GSPC, daily, context); the calendar-year YTD return % (latest close / previous year-end close - 1); and the drawdown % from the running peak within the calendar year (close / YTD running peak - 1, peak starting at the previous year-end close). No API key. Latest (2026-12-16): close 6,974.08, YTD about +1.9%, drawdown from the 2026-10-06 peak about -10.8% (deepest this year about -11.8% on 2026-12-15). Yahoo returns about 2 years of history (since 2026-12-18), so earlier midterm years are still not shown, but the previous year-end close no longer drops out in the last days of December (Q38). No alerts: averages are not alert rules, so alerts are TBD (Q37-Q39). ClearValue's 7.1% / 5% and Oppenheimer's ~16% are shown only as cited observations.

新增“中期选举年标普走势”标签页（T17），标明为美国股市季节性：标普500点位（Yahoo ^GSPC，日度，作背景）；年内（YTD）涨跌幅（最新收盘 / 上年末收盘 - 1）；以及距年内高点回撤（收盘 / 年内滚动高点 - 1，高点从上年末收盘起算）。无需API密钥。最新值（2026-12-16）：收盘6,974.08，年内约+1.9%，距2026-10-06高点回撤约-10.8%（年内最深约-11.8%，2026-12-15）。Yahoo返回约2年历史（2026-12-18起），因此仍不显示以往中期选举年，但12月最后几天不再丢失上年末收盘（Q38）。没有预警：平均值不是预警规则，预警待定（Q37-Q39）。ClearValue 的7.1%/5%和Oppenheimer的约16%仅作为引用的观察值显示。

## His thresholds / 他的阈值

| Card | Level / 数值 | What it is / 含义 | As of / 日期 |
|---|---|---|---|
| spx_midterm_level | TBD (not stated / 未明确) | Alert level TBD (index level is context only) | - |
| spx_midterm_ytd | 7.1 % | ClearValue's cited midterm-year averages: 7.1% average, 5% median calendar-year return - observations, NOT alerts *(not his / 非他所说)* | 2026-12-17 |
| spx_midterm_ytd | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| spx_midterm_drawdown | -16 % | Oppenheimer's historical average: roughly 16% average intra-year decline in midterm years since WWII - observation, NOT an alert *(not his / 非他所说)* | 2026-12-17 |
| spx_midterm_drawdown | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |

## Citations / 出处

Auto-transcribed (Whisper) speech; wording may be garbled and timestamps are approximate. 语音为自动转写，措辞可能有误，时间戳为近似值。

### spx_midterm_level

- **2026-01-20** · 市场概述2026年1月20日 · 00:01:41 · [video / 视频](https://youtu.be/k4kMSTvRdiA?t=101)
  - 中文: “但是同时也是一个 因为大选不大选 他中期选举 同时他也是一个波动的上涨的年 波动的牛市”
  - EN: “But at the same time, because it is... not a [presidential] election, it is the midterm election, it is also a year of rising with volatility, a volatile bull market.”
- **2026-01-20** · 市场概述2026年1月20日 · 00:31:57 · [video / 视频](https://youtu.be/k4kMSTvRdiA?t=1917)
  - 中文: “除了那个中期选举的一些波动以外”
  - EN: “Apart from some volatility around the midterm elections...”

### spx_midterm_level - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- The Stock Market's Midterm Election Pattern： 98 Years of Data.srt (ClearValue) · 00:00:26 (no public link / 无公开链接)
  - EN: “Therefore 2025 is the post-election year. We're currently in 2026, and this year is the midterm elections, which will be on November 3rd, 2026.”

### spx_midterm_ytd - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- The Stock Market's Midterm Election Pattern： 98 Years of Data.srt (ClearValue) · 00:04:51 (no public link / 无公开链接)
  - EN: “in the midterm year, which is 2026, and this year is historically the worst performing year within a presidential cycle. The average return of the stock market in a midterm year is 7.1%”
- The Stock Market's Midterm Election Pattern： 98 Years of Data.srt (ClearValue) · 00:05:04 (no public link / 无公开链接)
  - EN: “The median return is only 5%, and there's a 58.3% chance that the market's going to end up positive for the year”
- The Stock Market's Midterm Election Pattern： 98 Years of Data.srt (ClearValue) · 00:07:45 (no public link / 无公开链接)
  - EN: “The second thing is that we're working with a limited sample size”
- Stocks Have Done THIS After Every Midterm Election Since 1950.srt (ClearValue) · 00:06:15 (no public link / 无公开链接)
  - EN: “12 months after the midterm elections, the stock market was higher on average by 15.4%.”
- Stocks Have Done THIS After Every Midterm Election Since 1950.srt (ClearValue) · 00:06:35 (no public link / 无公开链接)
  - EN: “the stock market ended up 19 out of 19 times.”
- Stocks Have Done THIS After Every Midterm Election Since 1950.srt (ClearValue) · 00:07:23 (no public link / 无公开链接)
  - EN: “then the stock market has gone up 84% of the time, 12 months after the midterms.”

### spx_midterm_drawdown - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- The Stock Market's Midterm Election Pattern： 98 Years of Data.srt (ClearValue) · 00:04:51 (no public link / 无公开链接)
  - EN: “in the midterm year, which is 2026, and this year is historically the worst performing year within a presidential cycle.”
- Stocks Have Done THIS After Every Midterm Election Since 1950.srt (ClearValue) · 00:06:35 (no public link / 无公开链接)
  - EN: “In the past 19 midterm elections, 12 months after the election, the stock market ended up 19 out of 19 times.”

---
Not investment advice. Generated by tools/gen_core_docs.py from config/cards.yaml / 非投资建议，由 tools/gen_core_docs.py 根据 config/cards.yaml 生成。
