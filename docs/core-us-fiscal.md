# US fiscal & debt service: national debt, deficit and interest outlays (ClearValue, not Shanghao)
# 美国财政与债务付息：国债、赤字与利息支出（ClearValue，非Shanghao）

[← README](../README.md)

## Key logic / 核心逻辑

ClearValue Round 2 (C2), from ClearValue (English personal-finance and investing channel, NOT Shanghao). ClearValue argues the US government keeps spending more than it collects, so the debt grows by roughly $2 trillion a year: it cites a $1.78 trillion FY2025 deficit, Treasury borrowing of $739 billion expected for Q3 2026, and total debt of $39.7 trillion heading toward $41 trillion. It frames the burden as debt-to-GDP (122% and 127% cited; 32% in 1982) and calls above 100% 'unsustainable' for a major economy, which is its view, not an official rule. It links rising debt and higher rates to interest costs: about $970 billion in 2025, about $1.0-1.1 trillion in 2026, $827 billion through June of FY2026, and $0.22 of every tax dollar going to interest. Definition note: FRED GFDEGDQ188S is gross federal debt (121.2% of GDP in Q2 2026); debt held by the public, which economists usually use, was about 100% of GDP at end FY2026 (CBO via AAF). US metrics only: Canada's federal debt (accumulated deficit) was 40.2% of GDP, its deficit 1.2% of GDP and its interest ratio 10.2% of revenues in 2025-26 (Finance Canada). Shanghao takes a different view: he said there is no great need to worry about US debt (2025-05-20), cited here as context only.

ClearValue 第二轮（C2），来自 ClearValue（英文个人理财与投资频道，不是 Shanghao）。ClearValue 认为美国政府持续入不敷出，债务每年约增加2万亿美元：他引用2025财年赤字1.78万亿美元、2026年第三季度财政部预计借款7390亿美元，以及债务总额39.7万亿美元、将升至约41万亿美元。他用债务占GDP比例衡量负担（引用122%和127%；1982年为32%），并称主要经济体超过100%即“不可持续”，这是他的观点，并非官方规则。他把债务增加和利率上升与利息成本联系起来：2025年约9700亿美元，2026年约1.0-1.1万亿美元，2026财年截至6月已付8270亿美元，每1美元税收中有0.22美元用于付息。口径说明：FRED GFDEGDQ188S 是联邦债务总额（2026年第二季度占GDP 121.2%）；经济学家通常使用的公众持有债务在2026财年末约为GDP的100%（CBO，经AAF）。这些仅为美国指标：加拿大联邦债务（累计赤字）2025-26年度占GDP 40.2%，赤字占GDP 1.2%，利息比率占收入10.2%（加拿大财政部）。Shanghao 的看法不同：他说没有特别大的必要去担心美国债务（2025-05-20），此处仅作背景引用。

## On the dashboard / 看板上的处理

New 'US fiscal & debt service' tab (T15), labelled as US data, not Canadian: gross federal debt as % of GDP (FRED GFDEGDQ188S, quarterly); federal surplus/deficit as % of GDP (FRED FYFSGDA188S, fiscal year, negative = deficit); federal interest payments (FRED A091RC1Q027SBEA, quarterly SAAR, $bn); and interest payments as % of federal current receipts (A091RC1Q027SBEA / FGRECPT, same quarter). All need FRED_API_KEY. Latest: debt/GDP 121.2% (Q2 2026), deficit/GDP -5.8% (FY2025), interest about $1,329bn SAAR and interest/receipts about 21.8% (Q3 2026). No alerts: no sourced cut-off, so alerts are TBD (Q31-Q33). ClearValue's 122%, 127%, >100% and $0.22 figures are shown only as his cited observations.

新增“美国财政与债务付息”标签页（T15），标明为美国数据、非加拿大：联邦债务总额占GDP比例（FRED GFDEGDQ188S，季度）；联邦盈余/赤字占GDP比例（FRED FYFSGDA188S，财年，负值为赤字）；联邦利息支出（FRED A091RC1Q027SBEA，季度，按年率，十亿美元）；以及利息支出占联邦经常性收入比例（A091RC1Q027SBEA / FGRECPT，同一季度）。均需要 FRED_API_KEY。最新值：债务/GDP 121.2%（2026年第二季度），赤字/GDP -5.8%（2025财年），利息约1.329万亿美元（年率），利息/收入约21.8%（2026年第三季度）。没有预警：没有有来源的临界值，预警待定（Q31-Q33）。ClearValue 的122%、127%、>100%和0.22美元等数字仅作为其引用的观察值显示。

## His thresholds / 他的阈值

| Card | Level / 数值 | What it is / 含义 | As of / 日期 |
|---|---|---|---|
| us_debt_gdp | 127 % | ClearValue's cited figures: 122% and 127% debt-to-GDP - observations, NOT alerts; FRED gross debt Q2 2026 is 121.2% *(not his / 非他所说)* | 2026-12-17 |
| us_debt_gdp | 100 % | ClearValue's '>100% is unsustainable' - his view, NOT a sourced alert *(not his / 非他所说)* | 2026-12-17 |
| us_debt_gdp | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| us_deficit_gdp | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| us_interest_outlays | TBD (not stated / 未明确) | ClearValue's cited figures: ~$1.0-1.1 trillion a year (2026) - observations, NOT alerts | - |
| us_interest_outlays | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| us_interest_to_receipts | 22 % | ClearValue's cited figure: $0.22 of every tax dollar (FY2026) - observation, NOT an alert *(not his / 非他所说)* | 2026-12-17 |
| us_interest_to_receipts | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |

## Citations / 出处

Auto-transcribed (Whisper) speech; wording may be garbled and timestamps are approximate. 语音为自动转写，措辞可能有误，时间戳为近似值。

### us_debt_gdp

- **2025-05-20** · 市场概述2025年5月20日 · 00:26:56 · [video / 视频](https://youtu.be/Dkj18czDj_k?t=1616)
  - 中文: “所以我觉得 其实没有特别大的必要去担心美国债务”
  - EN: “So I think there is really no great need to worry about US debt.”
- **2026-09-01** · 市场概述2026年9月1日 · 00:13:28 · [video / 视频](https://youtu.be/df816GNfpPw?t=808)
  - 中文: “就是你不要觉得什么美国欠债 有美国债务问题 没有的”
  - EN: “Don't think that because the US owes debt there is a US debt problem - there isn't.”

### us_interest_outlays

- **2026-11-10** · 市场概述2026年11月10日 · 00:30:06 · [video / 视频](https://youtu.be/63vcms-Sw6w?t=1806)
  - 中文: “这个Term premium上升就是必然 这是一个长期必然的事情”
  - EN: “The term premium rising is inevitable - a long-term certainty.”

### us_interest_to_receipts

- **2025-05-20** · 市场概述2025年5月20日 · 00:26:46 · [video / 视频](https://youtu.be/Dkj18czDj_k?t=1606)
  - 中文: “所以美国债务情况 我不觉得很严重”
  - EN: “So the US debt situation - I don't think it is very serious.”

### us_debt_gdp - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- The U.S. Can’t Afford a Recession — So They’ll Print Trillions.srt (ClearValue) · 00:06:57 (no public link / 无公开链接)
  - EN: “at 122%. So this shows you the debts compared to the size of the economy. The higher it is, of course, the worse our situation is.”
- The U.S. Can’t Afford a Recession — So They’ll Print Trillions.srt (ClearValue) · 00:05:41 (no public link / 无公开链接)
  - EN: “as the national debt grows larger and becomes a higher percentage of the GDP, we get closer to that breaking point.”
- The United States is Headed for a Debt Crisis.srt (ClearValue) · 00:06:14 (no public link / 无公开链接)
  - EN: “Now back in 1982, debt to GDP was 32%. And right now it's at 127%.”
- The United States is Headed for a Debt Crisis.srt (ClearValue) · 00:08:51 (no public link / 无公开链接)
  - EN: “Now, when a major economy hits a debt to GDP level of greater than 100%, that is considered unsustainable”

### us_deficit_gdp - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- U.S. National Debt： Government Announces Massive New Borrowing.srt (ClearValue) · 00:03:38 (no public link / 无公开链接)
  - EN: “So if you take a look at fiscal year 2025, the government overspent by $1.78 trillion.”
- U.S. National Debt： Government Announces Massive New Borrowing.srt (ClearValue) · 00:00:46 (no public link / 无公开链接)
  - EN: “Treasury expects to borrow $739 billion in privately held net marketable debts.”
- The U.S. Can’t Afford a Recession — So They’ll Print Trillions.srt (ClearValue) · 00:06:34 (no public link / 无公开链接)
  - EN: “So it's a $2 trillion deficit this year, and that's going to be $2 trillion more of additional debts.”
- The U.S. Can’t Afford a Recession — So They’ll Print Trillions.srt (ClearValue) · 00:05:11 (no public link / 无公开链接)
  - EN: “Recessions don't just slow down the economy. They hit the federal budget from both sides. Revenue goes down and spending goes up.”

### us_interest_outlays - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- US Government is Running Out of People to Borrow Money From.srt (ClearValue) · 00:10:03 (no public link / 无公开链接)
  - EN: “And then 2025 was $970 billion in interest expense. That's way more than we spent on the military.”
- US Government is Running Out of People to Borrow Money From.srt (ClearValue) · 00:10:09 (no public link / 无公开链接)
  - EN: “This year in 2026, it's going to be about $1.1 trillion of interest expense.”
- The Great Melt-Up： US Government will Manufacture a Crisis to Refinance National Debt.srt (ClearValue) · 00:01:54 (no public link / 无公开链接)
  - EN: “the U.S. government will spend more than $1 trillion on interest expense.”
- U.S. National Debt： Government Announces Massive New Borrowing.srt (ClearValue) · 00:05:41 (no public link / 无公开链接)
  - EN: “The government has paid interest expense of $827 billion already in this fiscal year.”

### us_interest_to_receipts - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- The United States is Headed for a Debt Crisis.srt (ClearValue) · 00:07:33 (no public link / 无公开链接)
  - EN: “So that means that for every dollar of taxes that you pay, $0.22 is going towards paying the government's interest on their debt.”
- The United States is Headed for a Debt Crisis.srt (ClearValue) · 00:06:48 (no public link / 无公开链接)
  - EN: “the government's going to end fiscal year 2026, paying $1.1 trillion just for interest.”
- The U.S. Can’t Afford a Recession — So They’ll Print Trillions.srt (ClearValue) · 00:10:14 (no public link / 无公开链接)
  - EN: “So this year, they're going to spend $1 trillion on interest payments, which is, of course, a lot.”

---
Not investment advice. Generated by tools/gen_core_docs.py from config/cards.yaml / 非投资建议，由 tools/gen_core_docs.py 根据 config/cards.yaml 生成。
