# US consumer health: spending, savings and credit-card delinquency (ClearValue, not Shanghao)
# 美国消费健康：支出、储蓄与信用卡逾期（ClearValue，非Shanghao）

[← README](../README.md)

## Key logic / 核心逻辑

ClearValue Round 1 (C4), from ClearValue (English personal-finance and investing channel, NOT Shanghao). ClearValue argues that Americans spending more money does not mean they buy more things, because headline spending and retail sales are in nominal dollars and can rise just because prices rise. Spending can also stay resilient while household finances weaken, because people draw down savings or borrow, for example on credit cards. In the Q2 2026 GDP video he notes personal income rose 0.2% in June while spending rose 0.3%, and cites the personal saving rate falling to 2.7%; he adds that a low saving rate does not automatically mean a recession, but savings are not unlimited. He also says one in five US households are behind on loan payments, the highest since 2008, according to the Federal Reserve. Data notes: BEA revises the saving rate, and the current vintage shows June 2026 at 4.2% (October 2026: 4.1%), so 2.7% is the figure as he cited it. US metrics only: Canada's household saving rate (StatCan) was 3.0% in Q3 2026, and Equifax Canada reports a 90+ day card delinquency rate (4.09% in Q3 2026), which is not comparable with the Fed's 30+ day bank series.

ClearValue 第一轮（C4），来自 ClearValue（英文个人理财与投资频道，不是 Shanghao）。ClearValue 认为美国人花的钱更多并不代表买的东西更多，因为支出和零售销售的标题数据是名义美元，可能只是因为物价上涨。即使家庭财务状况变差，支出也可能保持韧性，因为人们可以动用储蓄或借贷，例如刷信用卡。在2026年第二季度GDP视频中，他指出6月个人收入增长0.2%，而支出增长0.3%，并引用个人储蓄率降至2.7%；他也说低储蓄率并不必然意味着衰退，但储蓄并非无限。他还说五分之一的美国家庭贷款还款逾期，为2008年以来最高，据美联储。数据说明：美国经济分析局会修订储蓄率，当前版本显示2026年6月为4.2%（2026年10月为4.1%），因此2.7%是他当时引用的数字。这些仅为美国指标：加拿大家庭储蓄率（加拿大统计局）2026年第三季度为3.0%；Equifax Canada 公布的信用卡90天以上逾期率（2026年第三季度4.09%）与美联储30天以上的银行口径不可直接比较。

## On the dashboard / 看板上的处理

New 'US consumer health' tab (T14), labelled as US data, not Canadian: US personal saving rate (FRED PSAVERT, monthly); nominal vs real PCE YoY growth (FRED PCE and PCEC96, monthly); the inflation wedge = nominal YoY minus real YoY; and the credit-card delinquency rate at all commercial banks (FRED DRCCLACBS, quarterly, about 2 months lag). All need FRED_API_KEY. Latest: saving rate 4.1% (Oct 2026), nominal PCE YoY about +6.4% vs real about +2.5% (wedge about 3.9 pp), card delinquency 2.83% (Q3 2026). No alerts: no sourced cut-off, so alerts are TBD (Q28-Q30). ClearValue's 2.7% is shown only as its cited figure.

新增“美国消费与储蓄”标签页（T14），标明为美国数据、非加拿大：美国个人储蓄率（FRED PSAVERT，月度）；名义与实际PCE同比增速（FRED PCE与PCEC96，月度）；通胀楔子＝名义同比减实际同比；以及所有商业银行的信用卡逾期率（FRED DRCCLACBS，季度，滞后约2个月）。均需要 FRED_API_KEY。最新值：储蓄率4.1%（2026年10月），名义PCE同比约+6.4%，实际约+2.5%（楔子约3.9个百分点），信用卡逾期率2.83%（2026年第三季度）。没有预警：没有有来源的临界值，预警待定（Q28-Q30）。ClearValue的2.7%仅作为其引用的数字显示。

## His thresholds / 他的阈值

| Card | Level / 数值 | What it is / 含义 | As of / 日期 |
|---|---|---|---|
| us_saving_rate | 2.7 % | ClearValue's cited figure: 2.7% (June 2026, as he reported it) - observation, NOT an alert; current vintage shows 4.2% for June 2026 *(not his / 非他所说)* | 2026-12-17 |
| us_saving_rate | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| us_pce_yoy | TBD (not stated / 未明确) | No level - compare the two lines (alert TBD) | - |
| us_pce_wedge | TBD (not stated / 未明确) | No level - context chart (alert TBD) | - |
| us_cc_delinquency | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |

## Citations / 出处

Auto-transcribed (Whisper) speech; wording may be garbled and timestamps are approximate. 语音为自动转写，措辞可能有误，时间戳为近似值。

### us_saving_rate

- **2024-09-17** · 2024年9月17日 · 00:06:40 · [video / 视频](https://youtu.be/1wL-1Wx2mgc?t=400)
  - 中文: “我们现在美国的saving就是它的存款 跟疫情前大概是一半的水平50% 那么但是美国消费没有受到很大影响”
  - EN: “US savings are now about half the pre-pandemic level, but US consumption has not been much affected.”

### us_pce_yoy

- **2024-07-23** · 2024年7月23日 · 00:08:57 · [video / 视频](https://youtu.be/DGnE9rUyCCE?t=537)
  - 中文: “所以从消费角度来说你把通胀扣掉 你用算 你用实际的消费 把pc扣掉的话 它其实一直在涨”
  - EN: “From the consumption angle, if you strip out inflation, look at real consumption, strip out PCE, it has actually kept rising.”

### us_saving_rate - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- GDP Report： Americans Are Burning Through Their Savings.srt (ClearValue) · 00:06:19 (no public link / 无公开链接)
  - EN: “Personal spending, however, increased 0.3%. ... If you're spending more money faster than your income is growing, then where's that money coming from? For most people, for most households, it's coming from their savings.”
- GDP Report： Americans Are Burning Through Their Savings.srt (ClearValue) · 00:06:40 (no public link / 无公开链接)
  - EN: “The personal savings rate declined to just 2.7%, and I want you to take a look at the chart. This spans almost 70 years.”
- GDP Report： Americans Are Burning Through Their Savings.srt (ClearValue) · 00:07:04 (no public link / 无公开链接)
  - EN: “A low savings rate, like that's not going to automatically mean that the economy is headed for a recession. But ... money saved ... it's not unlimited.”
- Americans Are Spending More Money — But There's a BIG Problem.srt (ClearValue) · 00:04:47 (no public link / 无公开链接)
  - EN: “because people can draw down on their savings. They can borrow money. They can reduce discretionary purchases to cover, you know, essential expenses.”

### us_pce_yoy - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Americans Are Spending More Money — But There's a BIG Problem.srt (ClearValue) · 00:00:12 (no public link / 无公开链接)
  - EN: “But what if Americans are spending more money simply because things just cost more money?”
- Americans Are Spending More Money — But There's a BIG Problem.srt (ClearValue) · 00:01:41 (no public link / 无公开链接)
  - EN: “Retail sales are reported in nominal dollars. So in other words, the headline figures, they are not adjusted for inflation.”
- Americans Are Spending More Money — But There's a BIG Problem.srt (ClearValue) · 00:02:29 (no public link / 无公开链接)
  - EN: “higher spending doesn't automatically mean stronger consumer demand. Sometimes it simply means higher prices.”

### us_pce_wedge - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Americans Are Spending More Money — But There's a BIG Problem.srt (ClearValue) · 00:02:04 (no public link / 无公开链接)
  - EN: “but this time your bill comes out to $220. ... you spent 10% more money, right? But did you buy 10% more groceries? And the answer is no.”

### us_cc_delinquency - ClearValue, NOT Shanghao / ClearValue，非Shanghao

- Americans Are Spending More Money — But There's a BIG Problem.srt (ClearValue) · 00:04:05 (no public link / 无公开链接)
  - EN: “The American consumer is under pressure. One out of every five households in the U.S. are behind on a loan payments. And this is the highest it's been since 2008.”
- Americans Are Spending More Money — But There's a BIG Problem.srt (ClearValue) · 00:04:34 (no public link / 无公开链接)
  - EN: “Maybe they're going to cancel a vacation or maybe they're going to start relying more heavily on credit cards.”
- Americans Are Spending More Money — But There's a BIG Problem.srt (ClearValue) · 00:05:07 (no public link / 无公开链接)
  - EN: “But those adjustments ... they're not going to be unlimited. Eventually, households will ... run out of room to maneuver.”

---
Not investment advice. Generated by tools/gen_core_docs.py from config/cards.yaml / 非投资建议，由 tools/gen_core_docs.py 根据 config/cards.yaml 生成。
