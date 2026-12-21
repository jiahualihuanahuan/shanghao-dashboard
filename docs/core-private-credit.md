# Private credit & BDC stress: listed BDCs, alt managers & bank NDFI lending (second creator, not Shanghao; US data)
# 私人信贷与BDC压力：上市BDC、另类资管股与银行NDFI贷款（第二创作者，非Shanghao；美国数据）

[← README](../README.md)

## Key logic / 核心逻辑

Second creator (Shepherd Capital Markets, NOT Shanghao) flags private credit (~$1.8tn global AUM) as a hidden structural risk in US markets due to five vulnerabilities: (1) retail inflows into illiquid 5-10 year middle-market loans creating redemption mismatches (citing Blue Owl's OBDC II); (2) mark-to-model valuations masking losses until forced sales occur; (3) understated headline default rates (~2.4%); (4) big-bank indirect exposure via credit lines and lending to nonbank lenders; and (5) synchronized steep drawdowns across major alternative asset managers (OWL, BX, APO, KKR, CG), which behave like a slower-reversing 'credit event' rather than a short-lived geopolitical volatility shock. He emphasizes structural differences from 2008 and frames this as a risk-watch lens, not an automatic short signal. Industry best practice (Federal Reserve Oct 2026 FEDS Note, Boston Fed CPP2606 Aug 2026, MSCI 2026, Reuters Mar 2026) tracks daily mark-to-market listed BDCs (BIZD, ARCC, OBDC), listed BDCs relative to public high-yield bonds (BIZD/HYG) and equities (BIZD/SPY), major alt-manager drawdowns, and Federal Reserve H.8 commercial bank loans to NDFIs (FRED LNFACBM027NBOG, noting NDFI is broader than private credit alone). All four cards are US data, not Canadian.

第二创作者（Shepherd Capital Markets，非Shanghao）将规模约1.8万亿美元的私人信贷（Private Credit）视为美国市场最主要的隐藏结构性风险，并指出五大隐患：（1）面向散户开放带来的流动性错配（底层为5-10年非流动性贷款，以Blue Owl旗下OBDC II赎回激增被迫抛售资产为例）；（2）按模型估值（mark-to-model）而非按市价估值掩盖真实损失；（3）表面违约率（约2.4%）可能被低估；（4）大银行通过授信额度与贷款间接向非银机构放贷形成潜在传导；（5）头部私募/另类资管股（OWL、BX、APO、KKR、CG）同步大幅回撤，属于逆转更慢、影响更深的“信贷事件”而非短暂的地缘波动事件。他同时强调当前架构与2008年不同，仅作为风险观察框架而非直接做空信号。行业通行做法（美联储2026年10月FEDS Note、波士顿联储CPP2606、MSCI与路透）结合日频按市价交易的上市BDC（BIZD、ARCC、OBDC）、BDC相对公开高收益债（HYG）与标普500（SPY）强弱、头部另类资管股回撤，以及美联储H.8商业银行对非存款金融机构（NDFI）贷款余额（FRED LNFACBM027NBOG，需注意NDFI口径宽于单一私人信贷）交叉监测。四张卡片均为美国数据，非加拿大数据。

## On the dashboard / 看板上的处理

New tab T29 (Shepherd Capital Markets · Not Shanghao; US data, not Canadian): 52w drawdowns of listed BDCs (2026-12-18: BIZD -18.6%, ARCC -14.6%, OBDC -18.0%), BIZD/HYG (-13.4% 1Y) & BIZD/SPY (-24.2% 1Y) rebased relative strength, 52w drawdowns of five alt managers (OWL -42.8%, CG -43.6%, KKR -32.1%, BX -30.5%, APO -25.3%), and US commercial bank loans to NDFIs (FRED LNFACBM027NBOG, Nov 2026 $2,138.6bn, needs FRED_API_KEY). No automated alerts set (Q66, Q67).

新标签页T29（Shepherd Capital Markets · 非Shanghao；美国数据，非加拿大）：上市BDC距52周高点回撤（2026年12月18日：BIZD -18.6%、ARCC -14.6%、OBDC -18.0%）、BIZD相对HYG（1年-13.4%）与SPY（1年-24.2%）强弱、五大另类资管股52周回撤（OWL -42.8%、CG -43.6%、KKR -32.1%、BX -30.5%、APO -25.3%），以及美国商业银行对NDFI贷款余额（FRED LNFACBM027NBOG，2026年11月2,138.6十亿美元，需FRED_API_KEY）。不设自动预警（Q66、Q67）。

## His thresholds / 他的阈值

| Card | Level / 数值 | What it is / 含义 | As of / 日期 |
|---|---|---|---|
| pc_bdc_dd | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| pc_bdc_vs_hy | 100 100=start | 100 reference line (start of window; NOT an alert) *(not his / 非他所说)* | 2026-12-21 |
| pc_bdc_vs_hy | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| pc_alt_managers_dd | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |
| us_bank_ndfi_loans | TBD (not stated / 未明确) | Alert level TBD (no sourced cut-off) | - |

## Citations / 出处

Auto-transcribed (Whisper) speech; wording may be garbled and timestamps are approximate. 语音为自动转写，措辞可能有误，时间戳为近似值。

### pc_bdc_dd - second creator, NOT Shanghao / 第二位创作者，非Shanghao

- 当前美国市场最大的隐藏风险 - Private Credit私人信贷.srt · 00:08:54 (no public link / 无公开链接)
  - 中文: “它第一层问题也是最大的一层问题 就是它的这种不透明性……叫做mark to model……我们的这个估值模型说它值多少钱 那就是值多少钱”
  - EN: “Its first and biggest problem is opacity — mark-to-model valuation rather than mark-to-market, so the model dictates what the asset is worth.”
- 当前美国市场最大的隐藏风险 - Private Credit私人信贷.srt · 00:15:31 (no public link / 无公开链接)
  - 中文: “最有名的就是这个Blue Owl Capital 他们把自己的这个OBDC2 这个基金是一个面向散户的基金 因为看到了一个200%在赎回上面的暴增 他们就需要被迫卖出600个million左右的资产”
  - EN: “Most notably Blue Owl Capital's retail-facing OBDC II fund saw a 200% jump in redemptions and had to sell roughly $600m of assets to meet requests.”

### pc_bdc_vs_hy - second creator, NOT Shanghao / 第二位创作者，非Shanghao

- 当前美国市场最大的隐藏风险 - Private Credit私人信贷.srt · 00:11:46 (no public link / 无公开链接)
  - 中文: “第三个点呢 他因为这种不透明性 所以他如果投的有一些东西 已经破产的话呢 其实我们是不能明显的看得到的……headline default rate 差不多是2.4%左右 但是很多人觉得这个数字太低了”
  - EN: “Third, because of opacity, troubled borrowers are not immediately visible; the headline default rate is around 2.4%, which many view as understated.”

### pc_alt_managers_dd - second creator, NOT Shanghao / 第二位创作者，非Shanghao

- 要跌？债券恐慌指数暴涨21%！系统性危机？私募基金巨头高点回落50%！.srt · 00:14:25 (no public link / 无公开链接)
  - 中文: “但是我们如果看private equity private credit里面的这些情况 这个就属于credit event了 属于一个信贷的这样的一个事件 这种事件的逆转程度 或者说逆转的速度 它完全要比这种战争引起的volatility event 要慢的多 要来的深的多”
  - EN: “Stress in private equity and private credit is a credit event — it reverses much more slowly and cuts deeper than a war-driven volatility event.”
- 要跌？债券恐慌指数暴涨21%！系统性危机？私募基金巨头高点回落50%！.srt · 00:14:49 (no public link / 无公开链接)
  - 中文: “在这种各种各样的掩护下 像什么KKR 像什么Apollo Carlyle Blue Isle Capital 全是一个走势”
  - EN: “Beneath headline distractions, KKR, Apollo, Carlyle, and Blue Owl Capital are all moving in the same downward pattern.”

### us_bank_ndfi_loans - second creator, NOT Shanghao / 第二位创作者，非Shanghao

- 当前美国市场最大的隐藏风险 - Private Credit私人信贷.srt · 00:18:19 (no public link / 无公开链接)
  - 中文: “美联储出的这个报告里面有讲 现在大银行 对于这些private credit的投资 能高达1.57个trillion这么高……大银行表面说我不做这个生意 但是背后呢 又把这些钱给这些private credit”
  - EN: “A Federal Reserve report shows big banks have ~$1.57 trillion in exposure to private credit — stepping back on the surface while indirectly funding private credit behind the scenes.”
- 当前美国市场最大的隐藏风险 - Private Credit私人信贷.srt · 00:23:58 (no public link / 无公开链接)
  - 中文: “那这个事情就以一个观察的角度去看 就可以了 不要把它当做一个我明天我就要去做空了 这样的一个基本面的理由 因为在这个里面的时间变数呢 还是一个非常大的变数”
  - EN: “Treat this as an observation lens rather than a reason to short tomorrow — timing is highly uncertain and structurally it differs from 2008.”

---
Not investment advice. Generated by tools/gen_core_docs.py from config/cards.yaml / 非投资建议，由 tools/gen_core_docs.py 根据 config/cards.yaml 生成。
