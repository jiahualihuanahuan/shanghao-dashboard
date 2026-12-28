# US margin debt & deleveraging: FINRA margin debt, free credit balances & S&P 500 (ClearValue, not Shanghao; US data)
# 美国融资余额与去杠杆：FINRA融资余额、自由贷方余额与标普500（ClearValue，非Shanghao；美国数据）

[← README](../README.md)

## Key logic / 核心逻辑

Daily concept pick 2026-12-28. ClearValue (Not Shanghao), in 'Margin Debt： How Investors Lose Everything in The Stock Market', explains that borrowing from a broker amplifies gains and losses. When prices fall, margin calls can force investors to sell, creating a negative feedback loop; an investor who is liquidated may miss the recovery. His view that the Federal Reserve would rescue the market after a crash is his opinion. The Federal Reserve monitors financial leverage because excessive leverage can force institutions to cut lending or sell assets. The dashboard therefore tracks FINRA margin debt, its decline from previous records, its growth relative to the S&P 500, and its ratio to free credit balances. Canadian investor / 加拿大投资者: FINRA data cover US broker-dealers, not Canadian margin accounts. US rules (Regulation T: generally 50% initial margin; FINRA: generally 25% maintenance margin for long stocks) do not set Canadian requirements; Canadian dealers follow CIRO rules, which vary by security, and may set higher house requirements. TFSA, RRSP and FHSA accounts do not themselves provide margin loans; margin borrowing uses a separate non-registered margin account. US IRS Form 4952 does not apply in Canada: CRA allows most interest on money borrowed to earn investment income such as interest or dividends (line 22100), but not if the investment can produce only capital gains, and not interest on money borrowed to contribute to a TFSA, RRSP or FHSA. Canadian returns in CAD also depend on USD/CAD.

2026-12-28每日概念。ClearValue（非Shanghao）在《Margin Debt： How Investors Lose Everything in The Stock Market》中解释，向券商借款会同时放大收益和亏损。价格下跌可能引发追加保证金，迫使投资者卖出，形成负反馈循环；被强制平仓的投资者可能错过反弹。他认为崩盘后美联储会救助市场，这只是他的个人观点。美联储关注金融杠杆，因为过度杠杆可能迫使机构减少放贷或出售资产。因此看板跟踪FINRA融资余额、其距历史高点的降幅、相对标普500的增速，以及与自由贷方余额之比。加拿大投资者注意：FINRA是美国券商数据。美国Reg T/FINRA保证金规则不直接适用于加拿大，加拿大券商遵循CIRO规则；TFSA、RRSP和FHSA本身不能进行融资借款。CRA允许扣除大多数为赚取利息或股息而借款的利息，但仅产生资本利得的投资以及为供款TFSA、RRSP或FHSA而借款的利息不可扣除。

## On the dashboard / 看板上的处理

New tab T34 (ClearValue · Not Shanghao; US data, not Canadian): FINRA margin debt ($1,360.7bn, Nov 2026) and free credit balances ($427.1bn); year-over-year margin debt (+12.06%) vs S&P 500 (+7.24%), gap +4.82 pp; decline from the Jun 2026 record (-9.41%); debt / free credit (3.19x). FINRA monthly workbook and Yahoo daily data, no API key. Mapping in config/indicators.yaml (margin_debt). No automated alerts (Q79, Q80).

新标签页T34（ClearValue · 非Shanghao；美国数据，非加拿大）：FINRA融资余额（2026年11月13,607亿美元）与自由贷方余额（4,271亿美元）；融资余额同比（+12.06%）对比标普500（+7.24%），差值+4.82个百分点；距2026年6月高点-9.41%；融资余额/自由贷方余额3.19倍。FINRA月度数据与Yahoo日频数据，无需API密钥。映射位于config/indicators.yaml（margin_debt）。不设自动预警（Q79、Q80）。

## His thresholds / 他的阈值

| Card | Level / 数值 | What it is / 含义 | As of / 日期 |
|---|---|---|---|
| margin_debt_levels | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) / 预警线待定 | - |
| margin_debt_growth | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) / 预警线待定 | - |
| margin_debt_gap | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) / 预警线待定 | - |
| margin_debt_deleveraging | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) / 预警线待定 | - |
| margin_debt_credit | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) / 预警线待定 | - |

## Citations / 出处

Auto-transcribed (Whisper) speech; wording may be garbled and timestamps are approximate. 语音为自动转写，措辞可能有误，时间戳为近似值。

### margin_debt_levels - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Margin Debt： How Investors Lose Everything in The Stock Market.srt (ClearValue) · 00:01:07 (no public link / 无公开链接)
  - 中文: “融资债务是投资者向券商借的钱”
  - EN: “margin debt is money that an investor borrows from their broker”
- Margin Debt： How Investors Lose Everything in The Stock Market.srt (ClearValue) · 00:02:20 (no public link / 无公开链接)
  - 中文: “融资债务会放大你的潜在收益”
  - EN: “Margin debt is going to amplify your potential gains.”

### margin_debt_growth - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Margin Debt： How Investors Lose Everything in The Stock Market.srt (ClearValue) · 00:04:31 (no public link / 无公开链接)
  - 中文: “金融体系中的融资债务总额创下新高”
  - EN: “the total margin debts in the financial system hits record highs.”
- Margin Debt： How Investors Lose Everything in The Stock Market.srt (ClearValue) · 00:02:20 (no public link / 无公开链接)
  - 中文: “融资债务会放大你的潜在收益”
  - EN: “Margin debt is going to amplify your potential gains.”

### margin_debt_gap - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Margin Debt： How Investors Lose Everything in The Stock Market.srt (ClearValue) · 00:04:31 (no public link / 无公开链接)
  - 中文: “金融体系中的融资债务总额创下新高”
  - EN: “the total margin debts in the financial system hits record highs.”
- Margin Debt： How Investors Lose Everything in The Stock Market.srt (ClearValue) · 00:04:58 (no public link / 无公开链接)
  - 中文: “这就像一个负反馈循环”
  - EN: “it's like a negative feedback loop.”

### margin_debt_deleveraging - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Margin Debt： How Investors Lose Everything in The Stock Market.srt (ClearValue) · 00:03:40 (no public link / 无公开链接)
  - 中文: “他们执行一项严格的规则，称为维持保证金”
  - EN: “They enforce a strict rule called the maintenance margin.”
- Margin Debt： How Investors Lose Everything in The Stock Market.srt (ClearValue) · 00:04:43 (no public link / 无公开链接)
  - 中文: “很多投资者被迫卖出股票”
  - EN: “a lot of investors are forced to sell their stocks”
- Margin Debt： How Investors Lose Everything in The Stock Market.srt (ClearValue) · 00:04:58 (no public link / 无公开链接)
  - 中文: “这就像一个负反馈循环”
  - EN: “it's like a negative feedback loop.”
- Margin Debt： How Investors Lose Everything in The Stock Market.srt (ClearValue) · 00:05:14 (no public link / 无公开链接)
  - 中文: “在我看来，美联储会出手救助”
  - EN: “Well, in my opinion, the Federal Reserve will come to the rescue.”

### margin_debt_credit - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Margin Debt： How Investors Lose Everything in The Stock Market.srt (ClearValue) · 00:01:07 (no public link / 无公开链接)
  - 中文: “融资债务是投资者向券商借的钱”
  - EN: “margin debt is money that an investor borrows from their broker”
- Margin Debt： How Investors Lose Everything in The Stock Market.srt (ClearValue) · 00:03:40 (no public link / 无公开链接)
  - 中文: “他们执行一项严格的规则，称为维持保证金”
  - EN: “They enforce a strict rule called the maintenance margin.”

---
Not investment advice. Generated by tools/gen_core_docs.py from config/cards.yaml / 非投资建议，由 tools/gen_core_docs.py 根据 config/cards.yaml 生成。
