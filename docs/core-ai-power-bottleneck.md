# AI power & grid bottleneck: turbines, off-grid power & electricity CPI (Shanghao, T6)
# AI电力与电网瓶颈：燃气轮机、离网供电与美国电价CPI（Shanghao，T6）

[← README](../README.md)

## Key logic / 核心逻辑

Shanghao Jin frames AI compute CapEx as an 'iron bucket' whose binding constraint is always its shortest plank (2026-11-03): higher interest rates do not stop data-center construction, but electricity supply, grid interconnection permitting ('电力路条'), and state-level politics do (2026-09-01, 2026-11-10). Citing US power data, he notes only 11-14 GW of ~35 GW expected capacity has permits, 78% of 43 GW abandoned capacity was killed by policy/permitting, GE Vernova (GEV) large turbines have 4-5 year lead times booked out to 2031, and Bloom Energy (BE) offers a behind-the-meter bypass. As power constraints bind, CapEx dollars divert from chips/memory toward power infrastructure. Industry queue data (Berkeley Lab Queued Up: 2026 Edition) and BLS US electricity CPI (FRED CUSR0000SEHF01, US data, not Canadian) track the physical and retail-price sides of the bottleneck.

Shanghao Jin将AI算力资本开支比作“铁桶”，市场永远聚焦于“最短的那个板”（2026-11-03）：加息本身不会阻止数据中心建设，真正拖慢进度的是电力供应、电网并网路条审批与州级政治阻力（2026-09-01、2026-11-10）。他援引美国电力数据指出，预期35GW新增算力中实际拿到通电路条的仅11-14GW，放弃的43GW中有78%被政策/审批卡掉；GE Vernova（GEV）大型燃气轮机交付已排至2031年（4-5年），而Bloom Energy（BE）等离网方案可绕过并网审批。当电力制约加剧时，资本开支会从芯片/存储分流至电力环节。行业并网队列数据（劳伦斯伯克利国家实验室Queued Up: 2026 Edition）与美国BLS电价CPI（FRED CUSR0000SEHF01，美国数据，非加拿大）分别跟踪物理与终端电价压力。

## On the dashboard / 看板上的处理

Supplemented tab T6 (ai): rebased AI power bottleneck basket (GEV, BE, GRID, XLU; Yahoo daily, no API key), power-vs-semis relative strength (GRID/SMH & XLU/SMH, rebased 100), and US electricity CPI YoY vs headline CPI YoY (FRED CUSR0000SEHF01, +3.74% YoY in Nov 2026; needs FRED_API_KEY; US data, not Canadian). No automated alerts set (Q70, Q71).

补充T6标签页（ai）：AI电力瓶颈篮子（GEV、BE、GRID、XLU，基期=100，Yahoo日频免密钥）、电力相对半导体强弱（GRID÷SMH与XLU÷SMH，基期=100），以及美国电价CPI同比对比总体CPI同比（FRED CUSR0000SEHF01，2026年11月同比+3.74%，需FRED_API_KEY，美国数据非加拿大）。不设自动预警（Q70、Q71）。

## His thresholds / 他的阈值

| Card | Level / 数值 | What it is / 含义 | As of / 日期 |
|---|---|---|---|
| ai_power_basket | TBD (not stated / 未明确) | Alert level TBD (no numeric price or drawdown rule from Shanghao) | - |
| ai_power_vs_semis | TBD (not stated / 未明确) | Alert level TBD (no numeric relative-strength rule from Shanghao) | - |
| us_electricity_cpi_yoy | TBD (not stated / 未明确) | Alert level TBD (no numeric electricity-CPI threshold from Shanghao) | - |

## Citations / 出处

Auto-transcribed (Whisper) speech; wording may be garbled and timestamps are approximate. 语音为自动转写，措辞可能有误，时间戳为近似值。

### ai_power_basket

- **2026-09-01** · 市场概述2026年9月1日 · 00:11:08 · [video / 视频](https://youtu.be/df816GNfpPw?t=668)
  - 中文: “它是电力的问题，是审批的问题，政策问题，这个会延缓数据中心，但是你加息加到10，对数据中心影响是0”
  - EN: “It is a power, permitting, and policy problem — that delays data centers, whereas raising rates even to 10% has zero direct effect on data-center builds.”
- **2026-09-01** · 市场概述2026年9月1日 · 00:29:56 · [video / 视频](https://youtu.be/df816GNfpPw?t=1796)
  - 中文: “现在路条能够通电的就11到14GW……我中间有放弃的是43GW，这个放弃的43GW中间78%是被政策性kill掉的，只有1%是项目方自己说不建”
  - EN: “Only 11 to 14 GW actually has grid interconnection permits; of 43 GW abandoned, 78% were killed by policy/permitting and only 1% by the developer walking away.”
- **2026-09-01** · 市场概述2026年9月1日 · 00:31:11 · [video / 视频](https://youtu.be/df816GNfpPw?t=1871)
  - 中文: “比方说用BE的那个方案，BE方案上去是不需要批准……但是如果你用GEV的这种大的发电机，你可能要等四年五年，现在的所有的这个发电机就GEV他们已经排到2031年”
  - EN: “Bloom Energy's (BE) behind-the-meter approach does not require grid approval; whereas GE Vernova (GEV) large turbines have a 4-5 year wait, already booked out to 2031.”
- **2026-11-10** · 市场概述2026年11月10日 · 00:00:38 · [video / 视频](https://youtu.be/63vcms-Sw6w?t=38)
  - 中文: “他们把那个德州给拿下了，那么德州本身之前已经停了很多项目，审批都已经停了，民主党明显对于建设AI数据中心看上去更加负面”
  - EN: “Texas had already paused many project approvals, and political shifts make AI data-center permitting look more challenging.”

### ai_power_vs_semis

- **2026-11-03** · 市场概述2026年11月3日 · 00:13:01 · [video / 视频](https://youtu.be/ZPJgzAP-iqU?t=781)
  - 中文: “就是你整一个算力的capex是一个铁桶，这个铁桶大家最关注的一定是你最短的那个板……关注点变成了regulation监管是不是批你的地，能不能拿电力路条、电力的设备、电网有没有电”
  - EN: “Compute CapEx is an iron bucket and the market always focuses on the shortest plank — attention has shifted to land permitting, grid interconnection permits, power equipment, and whether the grid has power.”
- **2026-11-03** · 市场概述2026年11月3日 · 00:18:31 · [video / 视频](https://youtu.be/ZPJgzAP-iqU?t=1111)
  - 中文: “当制约因素越来越多的时候，这个50块钱就会被分流嘛，我要去弄一些电力，或者我时间也是一个成本，这些被分流以后，就会导致分配到存储头上的钱会变少”
  - EN: “As constraints multiply, CapEx dollars get diverted toward securing power and time, leaving less marginal spend for memory and chips.”

### us_electricity_cpi_yoy

- **2026-09-01** · 市场概述2026年9月1日 · 00:30:20 · [video / 视频](https://youtu.be/df816GNfpPw?t=1820)
  - 中文: “放弃的43GW中间78%是被政策性kill掉的……其实老百姓中间没有获益，你们要建这么多东西跟我有什么关系，在民意上、在州政府层面，他们对这东西的压力越来越大”
  - EN: “78% of the 43 GW abandoned projects were killed by policy — ordinary voters see little direct benefit, so political pressure on state governments against data centers keeps rising.”

---
Not investment advice. Generated by tools/gen_core_docs.py from config/cards.yaml / 非投资建议，由 tools/gen_core_docs.py 根据 config/cards.yaml 生成。
