# China deflation, PMI & money-supply pulse (Shanghao)
# 中国通缩、PMI与货币供应脉搏（Shanghao）

[← README](../README.md)

## Key logic / 核心逻辑

Shanghao repeatedly calls China's deflation severe and says China exports deflation to the US, which holds down US inflation. In his 2025-12-30 year-end outlook (file named 市场概述2026年12月30日) he says China will keep deflating, that property has not bottomed and leverage is too high, and that China is printing money on a large scale but CPI still does not rise. On 2026-09-29 he again calls China severely deflationary and a force exporting deflation to the world; on 2026-09-01 he links it to squeezed oil demand. For policy, he says the test is whether money moves from M2 to M1 (2024-11-12). Industry practice looks beyond headline CPI: CEIBS (Oct 2026) notes the GDP deflator returned to about +0.9% in the first three quarters of 2026 after three years of decline, and PPI turned positive in March 2026 after 41 months of YoY declines, but the rebound was driven largely by commodity and electronics prices rather than broad domestic demand; NBS defines PMI above 50 as expansion and below 50 as contraction. Latest Nov 2026 (NBS/PBOC via Eastmoney): CPI +0.6% YoY, PPI +5.3% YoY, so headline prices no longer show outright deflation; manufacturing PMI 49.4 and non-manufacturing PMI 49.7, both below 50; M2 +7.1% YoY, M1 +4.2% YoY, M1-M2 scissors -2.9 pp. No automated alerts (Q75, Q76).

Shanghao多次称中国通缩严重，并认为中国向美国输出通缩，压低美国通胀。在2025-12-30年终展望（文件名为市场概述2026年12月30日）中，他说中国会继续通缩，房地产没有走到底、杠杆率太高，中国大规模印钱但CPI仍上不去。2026-09-29他再次称中国严重通缩，是向世界输出通缩的力量；2026-09-01他把这与挤压石油需求联系起来。对于政策，他认为关键在于钱能否从M2流向M1（2024-11-12）。行业通行做法不只看CPI：CEIBS（2026年10月）指出GDP平减指数在连续三年下降后，2026年前三季度回到约+0.9%，PPI在连续41个月同比下降后于2026年3月转正，但反弹主要来自大宗商品和电子产品价格，而非内需全面恢复；国家统计局定义PMI高于50为扩张、低于50为收缩。最新2026年11月（国家统计局/人民银行，经东方财富）：CPI同比+0.6%，PPI同比+5.3%，整体价格已不再显示明显通缩；制造业PMI 49.4、非制造业PMI 49.7，均低于50；M2同比+7.1%，M1同比+4.2%，M1-M2剪刀差-2.9个百分点。不设自动预警（Q75、Q76）。

## On the dashboard / 看板上的处理

New tab T32 (Shanghao): China CPI YoY (+0.6%, Nov 2026), PPI YoY (+5.3%) and CPI minus PPI gap (-4.7 pp); NBS manufacturing PMI (49.4) and non-manufacturing PMI (49.7) against the official 50 line; M1 YoY (+4.2%), M2 YoY (+7.1%) and the M1-M2 scissors (-2.9 pp). Eastmoney public data centre (NBS/PBOC), monthly, no API key. No automated alerts set (Q75, Q76).

新标签页T32（Shanghao）：中国CPI同比（2026年11月+0.6%）、PPI同比（+5.3%）及CPI减PPI差值（-4.7个百分点）；官方制造业PMI（49.4）与非制造业PMI（49.7），对照50荣枯线；M1同比（+4.2%）、M2同比（+7.1%）及M1-M2剪刀差（-2.9个百分点）。东方财富公开数据中心（国家统计局/人民银行），月度，无需API密钥。不设自动预警（Q75、Q76）。

## His thresholds / 他的阈值

| Card | Level / 数值 | What it is / 含义 | As of / 日期 |
|---|---|---|---|
| cn_cpi_ppi_yoy | < 0 % | 0% YoY: prices falling vs rising (standard definition boundary, NOT his; not an alert) *(not his / 非他所说)* | 2026-12-26 |
| cn_cpi_ppi_yoy | TBD (not stated / 未明确) | Alert level TBD (no numeric deflation threshold from Shanghao) | - |
| cn_pmi | < 50 idx | 50.0: NBS expansion/contraction line (official definition, NOT his; not an alert) *(not his / 非他所说)* | 2026-07-01 |
| cn_pmi | TBD (not stated / 未明确) | Alert level TBD (no numeric PMI threshold from Shanghao) | - |
| cn_money_pulse | TBD (not stated / 未明确) | Alert level TBD (no numeric M1/M2 or scissors threshold from Shanghao) | - |

## Citations / 出处

Auto-transcribed (Whisper) speech; wording may be garbled and timestamps are approximate. 语音为自动转写，措辞可能有误，时间戳为近似值。

### cn_cpi_ppi_yoy

- **2025-12-30** · 市场概述2026年12月30日 · 00:11:27 · [video / 视频](https://youtu.be/Vk43i8mBJlA?t=687)
  - 中文: “中国是不是继续通缩 中国会继续通缩的 中国通缩的情况还是比较严重”
  - EN: “Will China keep deflating? China will keep deflating; China's deflation is still fairly severe. (Filename says 2026-12-30; the episode is the 2025-12-30 year-end outlook.)”
- **2025-12-30** · 市场概述2026年12月30日 · 00:11:49 · [video / 视频](https://youtu.be/Vk43i8mBJlA?t=709)
  - 中文: “你看中国现在大规模在印钱 但是CPI还是上不去”
  - EN: “Look, China is printing money on a large scale now, but CPI still does not rise.”
- **2025-12-30** · 市场概述2026年12月30日 · 00:12:13 · [video / 视频](https://youtu.be/Vk43i8mBJlA?t=733)
  - 中文: “对美国的影响就是通缩 它输出的通缩”
  - EN: “The effect on the US is deflation; it exports deflation.”
- **2026-09-29** · 市场概述2026年9月29日 · 00:05:08 · [video / 视频](https://youtu.be/Ca6l5KCuGoc?t=308)
  - 中文: “中国是严重的通缩”
  - EN: “China is in severe deflation.”
- **2026-09-29** · 市场概述2026年9月29日 · 00:06:13 · [video / 视频](https://youtu.be/Ca6l5KCuGoc?t=373)
  - 中文: “中国是向世界输出通缩的就是缓和通胀的一个重要的重要的那个力量”
  - EN: “China exports deflation to the world, an important force that eases inflation.”
- **2026-09-01** · 市场概述2026年9月1日 · 00:14:31 · [video / 视频](https://youtu.be/df816GNfpPw?t=871)
  - 中文: “因为中国严重的通缩 所以中国经济体本身就在挤压”
  - EN: “Because of China's severe deflation, the Chinese economy itself is squeezing (oil demand).”

### cn_pmi

- **2025-03-04** · 2025年4月3日 · 00:06:15 · [video / 视频](https://youtu.be/eiD3P7mzSRU?t=375)
  - 中文: “那么就说中国的PMI跑过50以上了 包括我们看到中国的房地产在反弹”
  - EN: “China's PMI has moved above 50, and we see China's property market rebounding.”
- **2025-03-04** · 2025年4月3日 · 00:06:45 · [video / 视频](https://youtu.be/eiD3P7mzSRU?t=405)
  - 中文: “那么那个PMI在上升 那么美国的PMI大下降 那么是不是东升西降”
  - EN: “PMI is rising while US PMI falls sharply - is it 'the East rises, the West falls'?”

### cn_money_pulse

- **2024-11-12** · 2024年11月12日 · 00:29:42 · [video / 视频](https://youtu.be/jEHw9Kh5BlU?t=1782)
  - 中文: “本质上是看这个钱能不能从M2到M1去”
  - EN: “Essentially it depends on whether this money can move from M2 to M1.”
- **2025-12-30** · 市场概述2026年12月30日 · 00:11:49 · [video / 视频](https://youtu.be/Vk43i8mBJlA?t=709)
  - 中文: “你看中国现在大规模在印钱 但是CPI还是上不去”
  - EN: “China is printing money on a large scale now, but CPI still does not rise.”
- **2025-12-16** · 市场概述2025年12月16日 · 00:23:10 · [video / 视频](https://youtu.be/lnCZLLjkdDc?t=1390)
  - 中文: “其实甚至我们看到去年九月份开始 让基础货币M0增加了这么多 快翻倍了 然后都没有对实际通缩造成很好的控制”
  - EN: “Even base money M0 rose so much, nearly doubling, without controlling the actual deflation well.”

---
Not investment advice. Generated by tools/gen_core_docs.py from config/cards.yaml / 非投资建议，由 tools/gen_core_docs.py 根据 config/cards.yaml 生成。
