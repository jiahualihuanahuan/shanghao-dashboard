# Europe: sovereign spreads (OAT-Bund & BTP-Bund), EUR/USD & Europe vs US equities
# 欧洲：主权债利差（法德/意德）、欧元兑美元与欧股相对美股强弱

[← README](../README.md)

## Key logic / 核心逻辑

Daily concept picks 2026-12-16 & 2026-12-20, from Shanghao's own episodes. Part 1 (2026-12-16): he watches the France-Germany 10Y spread (OAT-Bund) as a sovereign-stress gauge — on 2026-10-06 it jumped from ~80 bp to 139 bp ('very, very bad'), spilling into French/European/US financials; on 2026-10-27 French 10Y topped 5% (first time since 2002) and the spread hit 168 bp; on 2026-11-10 he said the ECB could activate TPI but would not. Part 2 (2026-12-20): on 2025-03-18 and 2025-09-02 he argued that German fiscal expansion lifts Bund yields and squeezes peripheral Eurozone sovereigns (e.g. Italy BTP-Bund) because the ECB cannot monetize member debt like the Fed; meanwhile, equity markets' first-wave rally on German stimulus is an upside spike rather than a durable trend over the US once measured in USD ('all final accounting is in USD'). Observed levels only — no invented rules.

每日概念精选（2026-12-16 与 2026-12-20），来自 Shanghao 本人的节目。第一部分（2026-12-16）：他关注法德10年期利差（OAT-Bund）作为主权压力指标——2026-10-06 从约80个基点升至139个基点（“很恶劣”），传导至欧美金融股；2026-10-27 法国10年期收益率2002年以来首次破5%、利差至168；2026-11-10 称欧央行可用TPI但不会用。第二部分（2026-12-20）：2025-03-18 与 2025-09-02 他指出德国财政扩张推高德债收益率，在欧央行无法像美联储无限购债的约束下会挤压欧洲边缘国家债务（以意德 BTP-Bund 利差对照法德利差）；同时，欧股对德国财政刺激的第一波反应更像脉冲而非长期趋势，且全球资金最终按美元核算（跟踪 EUR/USD 及美元计价的 FEZ/SPY、EWG/SPY 相对强弱）。均为观察点位，不杜撰规则。

## On the dashboard / 看板上的处理

Europe tab (T12): France 10Y, Germany 10Y, OAT-Bund spread (bp + percentile bands), Italy BTP-Bund vs OAT-Bund spread (bp + percentile bands, FRED_API_KEY), EUR/USD spot (Yahoo), and Europe/Germany vs S&P 500 relative strength in USD (FEZ/SPY & EWG/SPY, rebased 100, Yahoo). No alerts: TBD (open questions Q25, Q64, Q65).

欧洲标签页（T12）：法国10年期、德国10年期、法德利差（基点+分位带）、意德 BTP-Bund 对比法德利差（基点+分位带，需 FRED_API_KEY）、EUR/USD 即期汇率（Yahoo）、欧洲与德国相对标普500强弱（FEZ/SPY 与 EWG/SPY 美元计价基期=100，Yahoo）。不设预警：待定（待决问题 Q25、Q64、Q65）。

## His thresholds / 他的阈值

| Card | Level / 数值 | What it is / 含义 | As of / 日期 |
|---|---|---|---|
| fr10y | > 5.0 % | Level he observed: first time above 5% since 2002 (observation, not a rule) | 2026-10-27 |
| de10y | TBD (not stated / 未明确) | Level TBD (he gives no Bund level) | - |
| fr_de_spread | >= 80 bp | Level he observed before the widening (about 80 bp; observation, not a rule) | 2026-10-06 |
| fr_de_spread | >= 139 bp | Level he observed after the jump (139 bp, 'very, very bad'; observation, not a rule) | 2026-10-06 |
| fr_de_spread | >= 168 bp | Level he observed (168 bp, 'not fully stopped bleeding'; observation, not a rule) | 2026-10-27 |
| fr_de_spread | TBD (not stated / 未明确) | Alert level TBD (no rule from him, no official line) | - |
| it_de_spread | TBD (not stated / 未明确) | Alert level TBD (no numeric rule from Shanghao; ECB TPI sets no official line) | - |
| eurusd | TBD (not stated / 未明确) | Alert level TBD (no numeric EUR/USD rule from Shanghao) | - |
| eu_us_rs | TBD (not stated / 未明确) | Alert level TBD (no numeric relative-strength rule from Shanghao) | - |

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

### it_de_spread

- **2025-03-18** · 市场概述  2025年3月18日 · 00:25:07 · [video / 视频](https://youtu.be/lAT8hx3BUtw?t=1507)
  - 中文: “对于边缘的国家……他们的赤字是一塌糊涂的，就你把德国的借债利息上升了，然后欧洲央行又不可以像买美债一样去买他们”
  - EN: “For peripheral European countries, their deficits are a mess; once German borrowing yields rise, the ECB cannot buy their bonds the way the Fed buys US Treasuries.”
- **2025-09-02** · 市场概述2025年9月2日（crypto） · 00:22:15 · [video / 视频](https://youtu.be/jMm60vvKZiI?t=1335)
  - 中文: “当德国和法国大规模要去消费，他们的国债的收益率变高，就是spread开始扩展……对那些欧洲边缘国家的影响是负面的，就是你欧洲如果以后出问题，是要出在这些边缘国家的债务的问题上面”
  - EN: “When Germany and France spend heavily, government bond yields rise and spreads widen; that is negative for peripheral European countries, and if Europe runs into trouble later it will be in peripheral sovereign debt.”
- **2026-10-13** · 市场概述2026年10月13日 · 00:14:29 · [video / 视频](https://youtu.be/xfiZFQJW3gk?t=869)
  - 中文: “但法国 德国 西班牙 这三个兄弟 对吧 他的那个credit spread 就他们三个 就是solvent credit spread都没有回来”
  - EN: “France, Germany and Spain — their sovereign credit spreads have not come back.”

### eurusd

- **2025-03-18** · 市场概述  2025年3月18日 · 00:23:31 · [video / 视频](https://youtu.be/lAT8hx3BUtw?t=1411)
  - 中文: “但是要知道所有最后的核算都是美元核算……一旦去杠杆的话，流动性一定是回到美国去的”
  - EN: “All final accounting is in US dollars; once deleveraging hits, liquidity inevitably flows back to the United States.”
- **2025-09-02** · 市场概述2025年9月2日（crypto） · 00:19:43 · [video / 视频](https://youtu.be/jMm60vvKZiI?t=1183)
  - 中文: “因为这财政政策在扩张的时候，它的货币政策就不一定会扩张很快，所以包括欧洲央行，它觉得现在interest rate happy with it，它不太寻求进一步的降息”
  - EN: “When fiscal policy expands, monetary policy does not necessarily ease fast; the ECB is comfortable with current interest rates and is not seeking further cuts.”

### eu_us_rs

- **2025-03-18** · 市场概述  2025年3月18日 · 00:23:59 · [video / 视频](https://youtu.be/lAT8hx3BUtw?t=1439)
  - 中文: “很多人说东升西降了……第一波反应市场特别是股票市场第一波反应往往是不对的，也就是说第一波反应欧洲的反应是说利好，然后德国重新军备，然后重新基建……它是一个tail risk，是往上的spike，不是趋势”
  - EN: “Many claim a secular shift away from the US, but the equity market's first-wave reaction to German rearmament and infrastructure is often wrong — it is an upside tail-risk spike, not a durable trend.”

---
Not investment advice. Generated by tools/gen_core_docs.py from config/cards.yaml / 非投资建议，由 tools/gen_core_docs.py 根据 config/cards.yaml 生成。
