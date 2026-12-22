# US housing & mortgage: home prices, 30-year rate and supply (ClearValue, not Shanghao)
# 美国房地产与房贷：房价、30年期利率与库存（ClearValue，非Shanghao）

[← README](../README.md)

## Key logic / 核心逻辑

ClearValue Round 3 (C3), from ClearValue (English personal-finance and investing channel, NOT Shanghao). ClearValue argues the US housing market is not crashing but is 'frozen': high home prices and high mortgage rates keep buyers out, while owners with about 3% mortgages will not sell and take a roughly 7% loan (the lock-in effect), so sales are at a 16-year low. He cites the 30-year fixed rate at 6.6% and 7.28%, says rates have been stuck in a 6-8% range for about four years, and calls above 7% 'very high'; in his opinion, if rates stay above 7% home prices could fall 2-4% in 2027. He explains that mortgage rates follow the 10-year Treasury plus a premium of about 1-2% for credit and prepayment risk. On prices he cites the NAR median existing-home price of $440,600 (+1.8% YoY, June 2026) and 4.6 months of supply (NAR existing homes), unchanged from a year earlier. On affordability he compares generations: 4.31 years of median household income to buy a median home in 2026 vs 3.2 in 1985, and a mortgage payment of 28% of household income in 2026 vs 32% in 1985. Data notes: the dashboard uses the Case-Shiller national repeat-sales index for price growth and Census/HUD months' supply of NEW houses, which differ from the Redfin/NAR/MLS figures he cites. US metrics only: Canada's posted 5-year conventional mortgage rate was 6.19% on 2026-12-16 (Bank of Canada); CREA reported 5.3 months of inventory and MLS HPI -2.9% YoY for November 2026. Shanghao does not discuss US housing as a rule; his remarks on fixed-rate mortgages (2024-07-16) and 30-year mortgage prepayment and MBS duration (2026-10-13) are cited as context only.

ClearValue 第三轮（C3），来自 ClearValue（英文个人理财与投资频道，不是 Shanghao）。ClearValue 认为美国房地产市场没有崩盘，而是处于“冻结”状态：高房价和高房贷利率让买家望而却步，而持有约3%房贷的业主不愿卖房再背上约7%的贷款（锁定效应），因此成交量降至16年低点。他引用30年期固定利率为6.6%和7.28%，称过去约四年利率一直在6-8%区间，并认为高于7%“非常高”；他个人认为如果利率维持在7%以上，2027年房价可能下跌2-4%。他解释房贷利率跟随10年期国债收益率，另加约1-2%的信用与提前还款风险溢价。房价方面，他引用NAR成屋销售中位价440,600美元（同比+1.8%，2026年6月），以及4.6个月的库存（NAR成屋），与一年前持平。负担能力方面，他做了代际比较：2026年购买中位价住房需要4.31年的家庭收入中位数，1985年为3.2年；月供占家庭收入的比例2026年为28%，1985年为32%。数据说明：看板用Case-Shiller全国重复交易指数衡量房价涨幅，用美国人口普查局/住房与城市发展部的新房待售月数衡量库存，与他引用的Redfin/NAR/MLS数据口径不同。这些仅为美国指标：加拿大五大银行挂牌5年期常规房贷利率2026-12-16为6.19%（加拿大央行）；加拿大房地产协会公布2026年11月库存为5.3个月，MLS房价指数同比-2.9%。Shanghao 没有把美国房地产当作规则讨论；他关于固定利率房贷（2024-07-16）以及30年期房贷提前还款与MBS久期（2026-10-13）的说法仅作背景引用。

## On the dashboard / 看板上的处理

US housing & mortgage tab (T16, ClearValue · not Shanghao; labelled US data, not Canadian): 30-year fixed mortgage rate (FRED MORTGAGE30US, weekly; 7.15% on 2026-12-17); mortgage-to-10Y spread (MORTGAGE30US minus DGS10, weekly); Case-Shiller national home price YoY % (FRED CSUSHPINSA, monthly, ~2-month lag, +2.1% YoY Sep 2026); months' supply of new houses (FRED MSACSR, monthly, 8.0 months Oct 2026); plus the 2026-12-22 housing-freeze & builder-pipeline supplement: Realtor.com median days on market (FRED MEDDAYONMARUS, 67 days Nov 2026 vs 64 Nov 2025), derived share of active listings with price cuts (PRIREDCOUUS / ACTLISCOUUS × 100, 29.8% Nov 2026; 33.5% Oct 2026), Census/HUD housing starts & building permits (FRED HOUST & PERMIT, both 1,191k SAAR Nov 2026; EXHOSLUSM495S is omitted because NAR limits FRED to 13 months), and US homebuilder ETFs 52-week drawdown (Yahoo ITB -26.7% and XHB -21.8% on 2026-12-21, no API key required). FRED cards need FRED_API_KEY. No alerts: no sourced cut-off, so alerts are TBD (Q34-Q36, Q68-Q69). ClearValue's cited figures (6.6%, 7.28%, 7%, 1-2%, 120 days / 13.1% NAR discount) are shown only as observations.

“美国房地产与房贷”标签页（T16，ClearValue · 非Shanghao；标明美国数据、非加拿大）：30年期固定房贷利率（FRED MORTGAGE30US，周度；2026-12-17为7.15%）；房贷与10年期国债利差（MORTGAGE30US 减 DGS10，周度）；Case-Shiller全国房价指数同比（FRED CSUSHPINSA，月度，滞后约2个月，2026年9月同比+2.1%）；新房待售月数（FRED MSACSR，月度，2026年10月8.0个月）；以及2026-12-22新增的“楼市冻结与建筑商供给管线”补充：Realtor.com挂牌在售天数中位数（FRED MEDDAYONMARUS，2026年11月67天，去年同期64天）、降价挂牌房源占比（PRIREDCOUUS / ACTLISCOUUS × 100，2026年11月29.8%，10月33.5%）、美国新屋开工与营建许可（FRED HOUST与PERMIT，2026年11月均为1,191千套年化；因NAR仅向FRED开放13个月滚动窗口故未采用EXHOSLUSM495S），以及美国建筑商ETF距52周高点回撤（Yahoo ITB -26.7%、XHB -21.8%，2026-12-21，无需API密钥）。FRED卡片需FRED_API_KEY。没有预警：无有来源临界值，预警待定（Q34-Q36、Q68-Q69）。ClearValue引用的数字仅作观察值显示。

## His thresholds / 他的阈值

| Card | Level / 数值 | What it is / 含义 | As of / 日期 |
|---|---|---|---|
| us_mortgage_30y | 7 % | ClearValue's cited figures: 6.6%, 7.28% and 'above 7%' 30-year rate - observations, NOT alerts *(not his / 非他所说)* | 2026-12-17 |
| us_mortgage_30y | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| us_mortgage_spread | 2 pp | ClearValue's rule of thumb: 10Y Treasury + about 1-2% - observation, NOT an alert *(not his / 非他所说)* | 2026-12-17 |
| us_mortgage_spread | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| us_home_prices_yoy | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| us_housing_supply | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off for US new-house supply) | - |
| us_housing_dom | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off; compare same calendar month YoY for seasonality) | - |
| us_price_cut_share | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off; compare same calendar month YoY for seasonality) | - |
| us_housing_starts_permits | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| us_homebuilders_dd | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |

## Citations / 出处

Auto-transcribed (Whisper) speech; wording may be garbled and timestamps are approximate. 语音为自动转写，措辞可能有误，时间戳为近似值。

### us_mortgage_30y

- **2024-07-16** · 2024年7月16日 · 00:27:47 · [video / 视频](https://youtu.be/Ht1dsdL9Qio?t=1667)
  - 中文: “现在有很多fix rate”
  - EN: “Now there are a lot of fixed-rate [mortgages].”
- **2026-10-13** · 市场概述2026年10月13日 · 00:03:14 · [video / 视频](https://youtu.be/xfiZFQJW3gk?t=194)
  - 中文: “所以30年的房贷”
  - EN: “So a 30-year mortgage [really becomes 30 years when rates rise and nobody prepays].”

### us_mortgage_spread

- **2026-10-13** · 市场概述2026年10月13日 · 00:03:14 · [video / 视频](https://youtu.be/xfiZFQJW3gk?t=194)
  - 中文: “所以30年的房贷”
  - EN: “So a 30-year mortgage [really becomes 30 years when rates rise and nobody prepays].”

### us_mortgage_30y - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Housing Market Update： Truth About Home Prices & Mortgage Rates.srt (ClearValue) · 00:04:14 (no public link / 无公开链接)
  - EN: “So the average mortgage interest rate on a 30-year fixed is currently at 6.6%.”
- Housing Market： Did Baby Boomers Have It Easier？.srt (ClearValue) · 00:00:52 (no public link / 无公开链接)
  - EN: “as of today the average mortgage interest rate on a thirty year fixed is 7.28%.”
- The Housing Market Is Now In Serious Trouble.srt (ClearValue) · 00:07:09 (no public link / 无公开链接)
  - EN: “Now, in my opinion, I believe that if mortgage interest rates stay above 7%,”
- The Housing Market Is Now In Serious Trouble.srt (ClearValue) · 00:02:28 (no public link / 无公开链接)
  - EN: “Well, if we look at the selling side, the primary reason would be the lock-in effect.”

### us_mortgage_spread - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Mortgage Rates Are Going Higher Because of the Government.srt (ClearValue) · 00:05:37 (no public link / 无公开链接)
  - EN: “So basically what I'm saying is that you just take a look at the interest rate on the 10-year treasury notes and then add about 1% to 2% on top of that for the added risk.”
- Housing Market Update： Truth About Home Prices & Mortgage Rates.srt (ClearValue) · 00:04:22 (no public link / 无公开链接)
  - EN: “Now this is very important to understand that mortgage interest rates are correlated with interest rates. On government debt, specifically the 10-year treasury notes.”

### us_home_prices_yoy - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Housing Market Update： Truth About Home Prices & Mortgage Rates.srt (ClearValue) · 00:00:34 (no public link / 无公开链接)
  - EN: “The median existing home price in the US is now at $440,600. And that's up 1.8% compared to 12 months ago.”
- Mortgage Rates Are Going Higher Because of the Government.srt (ClearValue) · 00:00:34 (no public link / 无公开链接)
  - EN: “data end of August, is $398,596. And I want to point out to you that that's actually up by 2.2% compared to 12 months ago.”
- The Housing Market Is Now In Serious Trouble.srt (ClearValue) · 00:07:32 (no public link / 无公开链接)
  - EN: “then I think the home prices are going to fall by 2, 3, 4%.”

### us_housing_supply - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Housing Market Update： Truth About Home Prices & Mortgage Rates.srt (ClearValue) · 00:01:36 (no public link / 无公开链接)
  - EN: “So there's 4.6 months of supply of unsold homes on the market right now.”
- Mortgage Rates Are Going Higher Because of the Government.srt (ClearValue) · 00:08:02 (no public link / 无公开链接)
  - EN: “it's basically depressed from historical norms. Like I would describe it as frozen in terms of the activity.”

### us_housing_dom - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- The Housing Market Is Now In Serious Trouble.srt (ClearValue) · 00:04:35 (no public link / 无公开链接)
  - EN: “And the longer that the home ends up sitting on the markets, the more likely it is that the seller is going to reduce their price. And this is coming from the National Association of Realtors... 120 days... average price reduction, yeah, might be 13.1%.”
- The Housing Market Is Now In Serious Trouble.srt (ClearValue) · 00:00:23 (no public link / 无公开链接)
  - EN: “So home sales have now plummeted to a 16-year low. And you can take a look at the chart of existing home sales to give you some context.”

### us_price_cut_share - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- The Housing Market Is Now In Serious Trouble.srt (ClearValue) · 00:04:35 (no public link / 无公开链接)
  - EN: “And the longer that the home ends up sitting on the markets, the more likely it is that the seller is going to reduce their price.”

### us_housing_starts_permits - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- The Housing Market Is Now In Serious Trouble.srt (ClearValue) · 00:00:50 (no public link / 无公开链接)
  - EN: “home builder's confidence has fallen to its lowest level in about 14 years... the biggest challenge being higher mortgage interest rates that are weighing on residential construction.”
- The Housing Market Is Now In Serious Trouble.srt (ClearValue) · 00:01:19 (no public link / 无公开链接)
  - EN: “if their confidence is weak with a pessimistic outlook, then that's not going to be a good sign for future housing supply... if they're going to build fewer homes, then that's obviously not going to be good for the situation.”

### us_homebuilders_dd - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- The Housing Market Is Now In Serious Trouble.srt (ClearValue) · 00:00:50 (no public link / 无公开链接)
  - EN: “home builder's confidence has fallen to its lowest level in about 14 years... the biggest challenge being higher mortgage interest rates that are weighing on residential construction.”

---
Not investment advice. Generated by tools/gen_core_docs.py from config/cards.yaml / 非投资建议，由 tools/gen_core_docs.py 根据 config/cards.yaml 生成。
