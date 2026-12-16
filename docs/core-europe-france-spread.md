# Europe: the France-Germany 10Y spread (OAT-Bund) as a sovereign-stress gauge
# 欧洲：法德10年期利差（OAT-Bund）作为主权压力指标

[← README](../README.md)

## Key logic / 核心逻辑

Daily concept pick 2026-12-16, from Shanghao's own episodes (Europe and the euro were a gap in the dashboard). He watches the spread of French government bonds over German Bunds: on 2026-10-06 it went from about 80 bp to 139 bp, 'very, very bad', raising French banks' funding costs and spilling into European and US financials; on 2026-10-27 the French 10Y was above 5% for the first time since 2002 and the spread reached 168 bp; on 2026-10-13 he called the European government spread one of the bigger 'small mines' set off by rate volatility; on 2026-11-10 he said French bonds were at a dangerous level and the ECB could use the TPI but would not. These are levels he observed, not rules. Data: OECD monthly-average 10Y yields (FRED), so the chart hides daily peaks (about 174 bp on 2026-10-22, Reuters).

每日概念精选（2026-12-16），来自 Shanghao 本人的节目（欧洲与欧元此前是看板的空白）。他关注法国国债相对德国国债的利差：2026-10-06 利差从约80个基点升到139个基点，他称为“很恶劣”，推高法国银行融资成本并蔓延到欧洲和美国金融股；2026-10-27 法国10年期收益率自2002年以来首次超过5%，利差到168；2026-10-13 他把欧洲国债利差称为利率波动引爆的较大“小雷”之一；2026-11-10 他说法国国债已到危险地步，欧洲央行可以用TPI但不会用。这些是他观察到的点位，不是规则。数据为OECD月均10年期收益率（FRED），因此图表看不到日内高点（2026-10-22约174个基点，路透）。

## On the dashboard / 看板上的处理

New Europe & France spread tab (T12): France 10Y, Germany 10Y, spread in bp with percentile bands. No alert: TBD, open question Q25. Needs FRED_API_KEY.

新增“欧洲与法德利差”标签页（T12）：法国10年期、德国10年期、利差（基点，含分位带）。不设预警：待定，见待决问题Q25。需要FRED_API_KEY。

## His thresholds / 他的阈值

| Card | Level / 数值 | What it is / 含义 | As of / 日期 |
|---|---|---|---|
| fr10y | > 5.0 % | Level he observed: first time above 5% since 2002 (observation, not a rule) | 2026-10-27 |
| de10y | TBD (not stated / 未明确) | Level TBD (he gives no Bund level) | - |
| fr_de_spread | >= 80 bp | Level he observed before the widening (about 80 bp; observation, not a rule) | 2026-10-06 |
| fr_de_spread | >= 139 bp | Level he observed after the jump (139 bp, 'very, very bad'; observation, not a rule) | 2026-10-06 |
| fr_de_spread | >= 168 bp | Level he observed (168 bp, 'not fully stopped bleeding'; observation, not a rule) | 2026-10-27 |
| fr_de_spread | TBD (not stated / 未明确) | Alert level TBD (no rule from him, no official line) | - |

## Citations / 出处

Auto-transcribed (Whisper) speech; wording may be garbled and timestamps are approximate. 语音为自动转写，措辞可能有误，时间戳为近似值。

### fr10y

- **2026-10-27** · 市场概述2026年10月27日 · 00:07:26 · [video / 视频](https://youtu.be/KwpuAfVKNQI?t=446)
  - 中文: “然后法国国债这么多年以来都没有都没有超过5% 也是2002年来第一次超过5%”
  - EN: “The French government bond had not been above 5% for many years; it is the first time above 5% since 2002.”
- **2026-11-10** · 市场概述2026年11月10日 · 00:31:06 · [video / 视频](https://youtu.be/63vcms-Sw6w?t=1866)
  - 中文: “欧洲央行它完全也没有出手 法国其实要让法国的国债其实已经到了一个比较危险的地步了”
  - EN: “The ECB has not acted at all; French government bonds have already reached a fairly dangerous level.”

### de10y

- **2026-10-06** · 市场概述2026年10月6日 · 00:20:24 · [video / 视频](https://youtu.be/ydZQ-kVeYHw?t=1224)
  - 中文: “这个是 欧洲国债和德债的利差 你可以看 它上升有多快”
  - EN: “This is the spread between European government bonds and German Bunds; you can see how fast it rose.”
- **2026-10-13** · 市场概述2026年10月13日 · 00:14:29 · [video / 视频](https://youtu.be/xfiZFQJW3gk?t=869)
  - 中文: “但法国 德国 西班牙 这三个兄弟 对吧 他的那个credit spread 就他们三个 就是solvent credit spread都没有回来”
  - EN: “But France, Germany and Spain, these three, their sovereign credit spreads have not come back.”

### fr_de_spread

- **2026-10-06** · 市场概述2026年10月6日 · 00:20:39 · [video / 视频](https://youtu.be/ydZQ-kVeYHw?t=1239)
  - 中文: “法债从80个点 跑到139 这个影响很恶劣很恶劣 国债的spread上升影响是最最恶劣的”
  - EN: “The French spread ran from 80 bp to 139; this impact is very, very bad; a rising government-bond spread has the worst impact of all.”
- **2026-10-13** · 市场概述2026年10月13日 · 00:17:42 · [video / 视频](https://youtu.be/xfiZFQJW3gk?t=1062)
  - 中文: “欧洲government spread 是一个相对比较大的东西 比还有的要更加严重一些 所以它会不会独立的 再形成一波流动性的问题 有可能 但是我判断概率不是那么大”
  - EN: “The European government spread is a relatively big one among the smaller risks; could it independently form another wave of liquidity problems? Possibly, but I judge the probability not that large.”
- **2026-10-27** · 市场概述2026年10月27日 · 00:07:44 · [video / 视频](https://youtu.be/KwpuAfVKNQI?t=464)
  - 中文: “法国国债spread到168 其实到现在都没有完全止血”
  - EN: “The French government bond spread reached 168, and it has still not fully stopped bleeding.”
- **2026-11-10** · 市场概述2026年11月10日 · 00:31:36 · [video / 视频](https://youtu.be/63vcms-Sw6w?t=1896)
  - 中文: “他现在对于 要去activate比方说 TPI其实可以activate 可以去用 就是法国就是你只要做出这个努力就行 但是他肯定是不会去用”
  - EN: “The ECB could activate the TPI, and France only needs to make the effort, but it certainly will not use it.”
- **2024-06-25** · 2024年6月25日 · 00:17:38 · [video / 视频](https://youtu.be/PMjOt-vsuqI?t=1058)
  - 中文: “那么法国大选导致法国奥茨奥茨就是法国的国债 法国的国债利率上了20个点”
  - EN: “The French election pushed French government bond (OAT) yields up 20 bp.”

---
Not investment advice. Generated by tools/gen_core_docs.py from config/cards.yaml / 非投资建议，由 tools/gen_core_docs.py 根据 config/cards.yaml 生成。
