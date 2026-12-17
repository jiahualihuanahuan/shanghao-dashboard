# Stocks vs bonds: does 60/40 still diversify? (ClearValue, not Shanghao)
# 股债关系：60/40还能分散风险吗？（ClearValue，非Shanghao）

[← README](../README.md)

## Key logic / 核心逻辑

Daily concept pick 2026-12-17, from ClearValue (English personal-finance and investing channel, NOT Shanghao). ClearValue says the classic 60% stocks / 40% bonds portfolio assumes that bonds rise when stocks fall, but on Liberation Day stocks and bonds fell together, and asks whether this is an anomaly or a new trend. Industry view: the BIS (Dec 2023) says the correlation of equity and bond returns turned from negative to increasingly positive with the inflation surge, weakening the role of bonds as a hedge; the Fed (FEDS Notes, Oct 2026) links bonds' safe-haven role to the inflation regime and notes that in March 2026 stocks and long government bonds fell together. Shanghao does not discuss 60/40 as a rule, but describes the same pattern: risk parity relied on stocks and bonds not moving together and that logic broke after the pandemic (2025-01-14); stocks and bonds fell together in the March 2026 oil/inflation scare (2026-03-24).

每日概念精选（2026-12-17），来自 ClearValue（英文个人理财与投资频道，不是 Shanghao）。ClearValue 指出经典的60%股票/40%债券组合假设股票下跌时债券上涨，但“解放日”时股债同跌，并追问这是偶然还是新趋势。业界观点：国际清算银行（2023年12月）指出，随着通胀飙升，股债收益相关性由负转正且越来越正，削弱了债券对股票的对冲作用；美联储（FEDS Notes，2026年10月）把债券的避险作用与通胀状态联系起来，并指出2026年3月股票和长期国债同跌。Shanghao 没有把60/40当作规则讨论，但描述过同样的现象：风险平价依赖股债不同步，疫情后这一逻辑被打破（2025-01-14）；2026年3月油价/通胀恐慌中股债双跌（2026-03-24）。

## On the dashboard / 看板上的处理

New 'Stocks vs bonds' tab (T13): rolling 60-day correlation of S&P 500 daily returns with a 10Y bond-price proxy (minus the daily change of the 10Y yield), plus the S&P 500 and US 10Y as the two legs. Below 0 = bonds hedge stocks; above 0 = stocks and bonds move together. Zero is a reference marker, not an alert; the alert is TBD (Q26, also asks about the window length). Latest on 2026-12-16: about -0.33. The Fed measures stock returns vs yield changes, so its signs are reversed; this card uses the bond-price direction like the BIS. Canadian note: the bond leg is US Treasuries, not Government of Canada bonds; ClearValue's view that long Treasuries should be 0% is its opinion and is not used (Q27).

新增“股债关系”标签页（T13）：标普500日收益与10年期国债价格替代指标（10年期收益率日变化取负）的60日滚动相关，另附标普500和美国10年期收益率两条腿。低于0表示债券对冲股票；高于0表示股债同向。0只是参考线，不是预警；预警待定（Q26，同时询问窗口长度）。2026-12-16最新约-0.33。美联储用股票收益对收益率变化计算相关，符号相反；本卡片与国际清算银行一样按债券价格方向。加拿大提示：债券腿是美国国债而非加拿大国债；ClearValue认为长期美债应为0%只是其个人观点，未采用（Q27）。

## His thresholds / 他的阈值

| Card | Level / 数值 | What it is / 含义 | As of / 日期 |
|---|---|---|---|
| stock_bond_corr | 0 corr | Sign boundary 0: below = bonds hedge stocks; above = stocks and bond prices move together (definition of the regime change, BIS/Fed; NOT an alert level) *(not his / 非他所说)* | 2026-12-17 |
| stock_bond_corr | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off; window length also open) | - |
| sb_spx | TBD (not stated / 未明确) | No level - context chart | - |
| sb_us10y | TBD (not stated / 未明确) | No level on this context chart (see US 10Y card) | - |

## Citations / 出处

Auto-transcribed (Whisper) speech; wording may be garbled and timestamps are approximate. 语音为自动转写，措辞可能有误，时间戳为近似值。

### stock_bond_corr

- **2025-01-14** · 2025年1月14日 · 00:20:14 · [video / 视频](https://youtu.be/tttumbkuDs4?t=1214)
  - 中文: “大家都比较熟悉的risk parity就是说比方说股债不同步然后我配股配债这个逻辑在疫情之后完全打破”
  - EN: “The familiar pre-pandemic risk parity idea - stocks and bonds not moving together, so you hold both - that logic was completely broken after the pandemic.”
- **2026-03-24** · 市场概述2026年3月24日 · 00:19:02 · [video / 视频](https://youtu.be/3l5m7wleIjA?t=1142)
  - 中文: “怕inflation上升 然后把利率和资本市场 把利率和风险市场全部打下去……现在就是股债双跌 上周又是股债双跌”
  - EN: “Fear of rising inflation pushes down rates markets and risk markets alike ... right now stocks and bonds are falling together, and last week again.”

### sb_spx

- **2026-03-24** · 市场概述2026年3月24日 · 00:19:04 · [video / 视频](https://youtu.be/3l5m7wleIjA?t=1144)
  - 中文: “现在就是股债双跌 上周又是股债双跌”
  - EN: “Right now stocks and bonds are falling together, and last week again.”

### stock_bond_corr - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- The 60⧸40 Investing Rule is Dead — Here's What's Replacing It.srt (ClearValue) · 00:02:24 (no public link / 无公开链接)
  - EN: “When stocks go down, investors should run towards bonds, and bonds should go up. But recently, it hasn't been working out like that. For example, when Liberation Day occurred, stocks went down, and bonds went down also.”
- The 60⧸40 Investing Rule is Dead — Here's What's Replacing It.srt (ClearValue) · 00:03:24 (no public link / 无公开链接)
  - EN: “So have these past few instances, been anomalies when they both go down together? Or is this a new trend?”

### sb_us10y - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- The 60⧸40 Investing Rule is Dead — Here's What's Replacing It.srt (ClearValue) · 00:03:08 (no public link / 无公开链接)
  - EN: “If bonds go down in price, then the interest rate goes up. There's an inverse relationship. And when interest rates go up, then the stock market goes down. So when bonds go down, stocks go down too.”

---
Not investment advice. Generated by tools/gen_core_docs.py from config/cards.yaml / 非投资建议，由 tools/gen_core_docs.py 根据 config/cards.yaml 生成。
