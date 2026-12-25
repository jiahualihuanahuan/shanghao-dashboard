# Yen carry trade: US-Japan rate gap, USD/JPY & Japan's Treasury holdings (ClearValue, not Shanghao; US & Japan data)
# 日元套息交易：美日利差、美元兑日元与日本持有美债（ClearValue，非Shanghao；美国与日本数据）

[← README](../README.md)

## Key logic / 核心逻辑

ClearValue (Not Shanghao; English personal-finance and investing channel) explains the yen carry trade in 'Japan's Yen Crisis is Becoming America's Problem': borrow yen at about 1%, sell the yen for dollars and buy US Treasuries yielding 3.75% to 5%+ (or stocks), keeping the difference. Years of this trade weaken the yen, which raises Japan's import costs. He says the trade 'may shrink in activity as the spread narrows' but will not disappear while Japan cannot raise rates close to US levels. He adds a spillover: Japan holds about $1.1tn of US Treasuries and could sell them for dollars to defend the yen, which would push US yields up; the Fed's FIMA repo facility lets foreign officials borrow dollars against Treasuries instead of selling. Industry practice (BIS: a carry trade is a leveraged cross-currency position designed to take advantage of interest rate differentials and low volatility; LSEG, Dec 2026: rate differentials remain the dominant driver of USD/JPY) tracks the US-Japan rate gap together with USD/JPY and positioning. The dashboard shows the US-Japan 10Y gap (2.25 pp on 2026-12-24) and 2Y gap (2.96 pp), USD/JPY (161.81) with the Nikkei rebased, and Japan's TIC Treasury holdings ($1,094.0bn, Oct 2026). US & Japan data, not Canadian. No automated alerts (Q73, Q74).

ClearValue（非Shanghao；英文个人理财与投资频道）在《Japan's Yen Crisis is Becoming America's Problem》中解释日元套息交易：以约1%的利率借入日元，卖出日元换美元，买入收益率3.75%至5%以上的美国国债（或股票），赚取利差。多年套息交易使日元走弱，推高日本进口成本。他认为随着利差收窄，套息交易规模可能缩小，但只要日本无法把利率提高到接近美国的水平，就不会消失。他还指出外溢风险：日本持有约1.1万亿美元美国国债，可能卖出美债换取美元以支撑日元，从而推高美国收益率；美联储FIMA回购便利允许外国官方机构以美债为抵押借入美元，而不必卖出美债。行业通行做法（BIS：套息交易是利用利差和低波动率的杠杆跨币种头寸；LSEG，2026年12月：利差仍是美元兑日元的主导驱动因素）是把美日利差与美元兑日元及持仓结合观察。看板展示美日10年期利差（2026-12-24为2.25个百分点）与2年期利差（2.96个百分点）、美元兑日元（161.81）与日经225（基期=100），以及日本持有美债（TIC，2026年10月10,940亿美元）。美国与日本数据，非加拿大数据。不设自动预警（Q73、Q74）。

## On the dashboard / 看板上的处理

New tab T31 (ClearValue · Not Shanghao; US & Japan data, not Canadian): US-Japan 10Y yield gap (2.25 pp on 2026-12-24) and 2Y gap (2.96 pp); USD/JPY (161.81) and Nikkei 225 rebased to 100; Japan's holdings of US Treasuries (TIC Table 5, $1,094.0bn in Oct 2026). Japan MOF daily JGB yields, Yahoo, US Treasury and TIC, no API key. No automated alerts set (Q73, Q74).

新标签页T31（ClearValue · 非Shanghao；美国与日本数据，非加拿大）：美日10年期利差（2026-12-24为2.25个百分点）与2年期利差（2.96个百分点）；美元兑日元（161.81）与日经225基期=100；日本持有美国国债（TIC表5，2026年10月10,940亿美元）。日本财务省日频国债收益率、Yahoo、美国财政部与TIC，无需API密钥。不设自动预警（Q73、Q74）。

## His thresholds / 他的阈值

| Card | Level / 数值 | What it is / 含义 | As of / 日期 |
|---|---|---|---|
| yen_carry_rate_gap | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| yen_carry_fx | 100 100=start | 100 reference line (start of window; NOT an alert) *(not his / 非他所说)* | 2026-12-25 |
| yen_carry_fx | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| yen_carry_japan_ust | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |

## Citations / 出处

Auto-transcribed (Whisper) speech; wording may be garbled and timestamps are approximate. 语音为自动转写，措辞可能有误，时间戳为近似值。

### yen_carry_rate_gap - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Japan's Yen Crisis is Becoming America's Problem.srt (ClearValue) · 00:01:09 (no public link / 无公开链接)
  - EN: “I would borrow as much money as I can from Japan and I'd stick that money into US treasuries and earn 3.75% up to, you know, a little bit more than 5% and I'd make the difference.”
- Japan's Yen Crisis is Becoming America's Problem.srt (ClearValue) · 00:01:28 (no public link / 无公开链接)
  - EN: “This is called the yen carry trade.”
- Japan's Yen Crisis is Becoming America's Problem.srt (ClearValue) · 00:12:45 (no public link / 无公开链接)
  - EN: “It may shrink in activity as the spread narrows, but it's not going to go away because Japan cannot raise their interest rate from 1% to 3.5%.”

### yen_carry_fx - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Japan's Yen Crisis is Becoming America's Problem.srt (ClearValue) · 00:01:52 (no public link / 无公开链接)
  - EN: “You have to sell that yen, you know, when you get the loan in yen, you sell that yen [and convert it to US dollars].”
- Japan's Yen Crisis is Becoming America's Problem.srt (ClearValue) · 00:02:18 (no public link / 无公开链接)
  - EN: “So this yen carry trade has been going on for years. [Institutions borrow in Japan,] they're selling the yen [and buying dollars].”

### yen_carry_japan_ust - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Japan's Yen Crisis is Becoming America's Problem.srt (ClearValue) · 00:07:23 (no public link / 无公开链接)
  - EN: “And you know what Japan can do? They can sell their US treasuries for dollars.”
- Japan's Yen Crisis is Becoming America's Problem.srt (ClearValue) · 00:08:22 (no public link / 无公开链接)
  - EN: “in like a fire sale type of situation, then the price of US treasuries is going to go down ... And then interest rates in America will shoot up.”

---
Not investment advice. Generated by tools/gen_core_docs.py from config/cards.yaml / 非投资建议，由 tools/gen_core_docs.py 根据 config/cards.yaml 生成。
