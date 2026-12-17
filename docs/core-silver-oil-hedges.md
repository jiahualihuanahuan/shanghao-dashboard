# Silver & oil: crash and inflation hedges? (ClearValue, not Shanghao)
# 白银与原油：避险还是抗通胀？（ClearValue，非Shanghao）

[← README](../README.md)

## Key logic / 核心逻辑

ClearValue Round 5 (C6), from ClearValue (English personal-finance and investing channel, NOT Shanghao). ClearValue buys silver because demand exceeds supply, because 'silver protects you from inflation', and because he sees it as cheap on the gold/silver ratio (about 100 at the time of his video vs a usual 40-80). He also warns that silver follows gold and that in a stock-market crash gold generally falls at first as investors sell to meet margin calls, so silver will most likely fall at first too. Separately he bought oil 'to hedge against a potential stock market crash' during the 2026 Strait of Hormuz supply shock, so that if oil spikes and stocks crash his portfolio falls less; he calls it not a risk-free trade. Industry view: the World Gold Council (Mar 2026) calls silver a hybrid, part precious and part industrial metal, more equity-sensitive in drawdowns than gold, which is the more reliable crisis diversifier. Oil hedges equities mainly in supply-shock regimes: the San Francisco Fed (Aug 2026) notes that oil supply shocks can bring falling stocks with rising oil (negative stock-oil correlation), while strong demand lifts both; Kilian and Park (2009) find the stock-market response depends on whether the oil move is supply- or demand-driven. The dashboard tests this directly with rolling 60-day correlations of daily % returns against the S&P 500. On 2026-12-16: silver about +0.55 and gold about +0.49 (both moving with stocks), Brent about -0.31 (oil moving against stocks, consistent with a supply-shock regime); silver 41.38 USD/oz and the gold/oil ratio about 42.2 barrels of Brent per ounce. Prices are global, USD-denominated futures; a Canadian investor also carries CAD/USD. Shanghao does not frame silver or oil as portfolio hedges; his remarks on silver's industrial demand and physical squeeze (2026-02-03) and on oil supply shocks (2026-03-24) are cited as context only.

ClearValue 第五轮（C6），来自 ClearValue（英文个人理财与投资频道，不是 Shanghao）。ClearValue 买白银的理由是需求大于供给、“白银能抗通胀”，以及按金银比看白银便宜（他录视频时约100，通常区间为40-80）。他也提醒白银通常跟随黄金，股市崩盘时投资者为应付追加保证金会抛售一切，黄金往往先跌，白银很可能也会先跌。另外，他在2026年霍尔木兹海峡供应冲击期间买入原油“对冲潜在的股市崩盘”，以便油价飙升、股市下跌时组合跌得少一些；他说这并非无风险交易。行业观点：世界黄金协会（2026年3月）称白银是混合型资产，兼具贵金属与工业金属属性，在股市下跌时比黄金更易随股票波动，黄金是更可靠的危机分散工具。原油主要在供应冲击状态下对冲股票：旧金山联储（2026年8月）指出，石油供应冲击可能带来股市下跌而油价上涨（股油负相关），而强劲需求会同时推高两者；Kilian 与 Park（2009）发现股市对油价冲击的反应取决于油价变动由供给还是需求驱动。看板用对标普500的60日滚动日收益率相关直接检验。2026-12-16：白银约+0.55、黄金约+0.49（均与股票同向），布伦特约-0.31（原油与股票反向，符合供应冲击状态）；白银41.38美元/盎司，金油比约每盎司黄金42.2桶布伦特。价格为全球美元计价期货；加拿大投资者还承担加元/美元汇率风险。Shanghao 没有把白银或原油当作组合对冲来论述；他关于白银工业需求与现货逼空（2026-02-03）和石油供应冲击（2026-03-24）的言论仅作背景引用。

## On the dashboard / 看板上的处理

New 'Silver & oil: crash & inflation hedges?' tab (T18): standalone silver futures price (Yahoo SI=F; T11 shows only gold and the gold/silver ratio); gold/oil ratio (GC=F / BZ=F, barrels of Brent per ounce of gold), linking T11 gold with the Brent of the oil-rates chain; silver and gold vs S&P 500 rolling 60-day return correlation; Brent vs S&P 500 rolling 60-day return correlation. No alerts: ClearValue's $50 silver exit floor is his personal plan, and 0 is shown only as a sign boundary; alert levels TBD (Q40-Q42). No API key needed.

新增“白银与原油：避险还是抗通胀？”标签页（T18）：单独的白银期货价格（Yahoo SI=F；T11只有黄金和金银比）；金油比（GC=F / BZ=F，每盎司黄金可买布伦特桶数），把T11的黄金与油价-利率链的布伦特联系起来；白银与黄金对标普500的60日滚动收益相关；布伦特对标普500的60日滚动收益相关。不设预警：ClearValue的50美元白银卖出底线是他个人计划，0只作为正负分界显示；预警待定（Q40-Q42）。无需API密钥。

## His thresholds / 他的阈值

| Card | Level / 数值 | What it is / 含义 | As of / 日期 |
|---|---|---|---|
| silver_price | 50 USD/oz | ClearValue's personal plan: will not sell below $50/oz; gold/silver ratio around 50 = start selling, around 40 = sell most - his own exit plan, NOT alerts *(not his / 非他所说)* | 2026-12-17 |
| silver_price | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| gold_oil_ratio | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off for the gold/oil ratio) | - |
| silver_spx_corr | 0 corr | Sign boundary 0: above = moves with stocks, below = hedges stocks (definition, NOT an alert) *(not his / 非他所说)* | 2026-12-17 |
| silver_spx_corr | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| oil_spx_corr | 0 corr | Sign boundary 0: below = oil tends to rise when stocks fall (supply-shock hedge), above = oil moves with stocks (definition, NOT an alert) *(not his / 非他所说)* | 2026-12-17 |
| oil_spx_corr | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |

## Citations / 出处

Auto-transcribed (Whisper) speech; wording may be garbled and timestamps are approximate. 语音为自动转写，措辞可能有误，时间戳为近似值。

### silver_price

- **2026-02-03** · 市场概述2026年2月3日 · 00:23:04 · [video / 视频](https://youtu.be/18mK6OEutyc?t=1384)
  - 中文: “白银为例白银当然用到很多地方 它实际有大量的使用 从那个光能发电那些都有使用”
  - EN: “Take silver: silver is of course used in many places, it has a lot of real use, including solar power generation.”
- **2026-02-03** · 市场概述2026年2月3日 · 00:25:44 · [video / 视频](https://youtu.be/18mK6OEutyc?t=1544)
  - 中文: “然后我是觉得白银确实是有实际需求的 黄金是 央行的实际需求更大了”
  - EN: “And I think silver really does have real demand; for gold, the real demand from central banks is larger.”

### gold_oil_ratio

- **2026-03-24** · 市场概述2026年3月24日 · 00:06:06 · [video / 视频](https://youtu.be/3l5m7wleIjA?t=366)
  - 中文: “因为油本身是一个供需极其inelastic”
  - EN: “Because oil itself is a market where supply and demand are extremely inelastic.”

### silver_spx_corr

- **2026-02-03** · 市场概述2026年2月3日 · 00:01:31 · [video / 视频](https://youtu.be/18mK6OEutyc?t=91)
  - 中文: “黄金白银比特币跌了很多”
  - EN: “Gold, silver and bitcoin fell a lot.”

### oil_spx_corr

- **2026-03-24** · 市场概述2026年3月24日 · 00:04:57 · [video / 视频](https://youtu.be/3l5m7wleIjA?t=297)
  - 中文: “百分之十的 油价上升导致0.04的PCE的上升导致0.1的GDP的下降”
  - EN: “A 10% rise in oil prices leads (per Goldman Sachs, as cited by him) to a 0.04 rise in PCE and a 0.1 fall in GDP.”
- **2026-03-24** · 市场概述2026年3月24日 · 00:05:15 · [video / 视频](https://youtu.be/3l5m7wleIjA?t=315)
  - 中文: “就是这一次的石油危机比73年比90年都要严重 就如果它能够延续很长时间”
  - EN: “This oil crisis is more serious than 1973 and 1990, if it can last a long time.”

### silver_price - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Why I’m Investing in Silver Now — Before the Price Surges.srt (ClearValue) · 00:00:47 (no public link / 无公开链接)
  - EN: “silver protects you from inflation. Silver has a proven history.”
- Why I’m Investing in Silver Now — Before the Price Surges.srt (ClearValue) · 00:07:23 (no public link / 无公开链接)
  - EN: “there is more demand for silver than there is supply. And when you have more demand than supply, it drives prices higher.”
- Why I’m Investing in Silver Now — Before the Price Surges.srt (ClearValue) · 00:11:08 (no public link / 无公开链接)
  - EN: “most of the time, the gold to silver ratio is in the 40 to 80 range. So it's common for the GSR to be around 60.”
- Why I’m Investing in Silver Now — Before the Price Surges.srt (ClearValue) · 00:13:53 (no public link / 无公开链接)
  - EN: “I am not willing to let go of any of my silver for less than $50 an ounce.”
- Why I’m Investing in Silver Now — Before the Price Surges.srt (ClearValue) · 00:16:56 (no public link / 无公开链接)
  - EN: “In the event of a stock market crash, most likely silver will initially fall, too.”

### gold_oil_ratio - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Gold Prices： Why I Believe They're Going Much Higher.srt (ClearValue) · 00:01:44 (no public link / 无公开链接)
  - EN: “The war involving Iran caused a major disruption to global energy markets, right? So oil prices surged, raising concerns about inflation.”
- Why I'm Investing in Oil — To Protect Against a Stock Market Crash.srt (ClearValue) · 00:13:15 (no public link / 无公开链接)
  - EN: “this is not a normal environment. This is a structural supply shock.”

### silver_spx_corr - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Why I’m Investing in Silver Now — Before the Price Surges.srt (ClearValue) · 00:16:04 (no public link / 无公开链接)
  - EN: “the price of silver generally follows the price of gold. So gold goes up, silver goes up.”
- Why I’m Investing in Silver Now — Before the Price Surges.srt (ClearValue) · 00:16:32 (no public link / 无公开链接)
  - EN: “If the stock market crashes, generally gold initially goes down.”
- Why I’m Investing in Silver Now — Before the Price Surges.srt (ClearValue) · 00:16:56 (no public link / 无公开链接)
  - EN: “In the event of a stock market crash, most likely silver will initially fall, too. So silver is not going to go straight up, especially if we have a correction or a crash.”

### oil_spx_corr - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Why I'm Investing in Oil — To Protect Against a Stock Market Crash.srt (ClearValue) · 00:00:12 (no public link / 无公开链接)
  - EN: “the world is experiencing the largest oil supply shock”
- Why I'm Investing in Oil — To Protect Against a Stock Market Crash.srt (ClearValue) · 00:09:21 (no public link / 无公开链接)
  - EN: “at the time of making this video, WTI crude oil is around $105 a barrel.”
- Why I'm Investing in Oil — To Protect Against a Stock Market Crash.srt (ClearValue) · 00:10:32 (no public link / 无公开链接)
  - EN: “what I'm doing is I'm buying oil to hedge against a potential stock market crash.”
- Why I'm Investing in Oil — To Protect Against a Stock Market Crash.srt (ClearValue) · 00:11:36 (no public link / 无公开链接)
  - EN: “But this is a real possibility that an oil shock”
- Why I'm Investing in Oil — To Protect Against a Stock Market Crash.srt (ClearValue) · 00:11:45 (no public link / 无公开链接)
  - EN: “This is not a risk-free trade.”

---
Not investment advice. Generated by tools/gen_core_docs.py from config/cards.yaml / 非投资建议，由 tools/gen_core_docs.py 根据 config/cards.yaml 生成。
