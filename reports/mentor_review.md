# Self-review from four perspectives / 四位“导师”视角的自我评审

These are our own readings of each researcher's published standards, used to stress-test the design. They are not the researchers' opinions, and nobody was contacted.
以下是我们按几位研究者已发表的研究标准所做的自我审视，不代表他们本人的意见，也没有联系任何人。

## 1. Jeffrey Rosenthal (University of Toronto) — where the real anomaly is / 真正的异常在哪里
- Critique: Ontario's scandal was found in prize claims (about 200 retailer wins vs about 57 expected), not in drawn numbers, and the conclusion was tested against generous alternative assumptions (about 123 expected). An audit of numbers alone cannot find insider fraud.
- Response: claims are scoped to the draws; the paper says BC retailer-win data are not public; power is reported so "no evidence" is not read as "proven fair".
- 批评：安省丑闻查的是领奖记录而不是号码，并对假设做了敏感性检验。只审计号码查不出内部人舞弊。
- 回应：结论限定在开奖本身；明确说明 BC 零售商中奖数据不公开；报告了检验功效，避免把“没发现异常”说成“证明公平”。

## 2. Christian Genest & Richard Lockhart — the right null / 正确的零分布
- Critique: naive chi-square tables are wrong for sampling without replacement; pairs matter as well as singles.
- Response: every global p-value comes from 5,000 simulated fair histories with the exact sampling scheme; GLS scaling reported for singles; pairs tested; Holm across the family.
- Open point: Benjamini–Hochberg across 50–52 per-number tests assumes positive dependence, not verified.
- 批评：不放回抽样下，直接套卡方表是错的；不能只看单号，还要看号码对。
- 回应：所有总体检验的 p 值都用 5,000 次按真实抽样方式模拟的公平历史得到；单号同时给出 GLS 缩放结果；检验了号码对；用 Holm 做多重校正。
- 未解决：逐号 BH 校正假设正相关依赖，未验证。

## 3. Sigrid Suetens & Jean-Robert Tyran — behaviour is the lever / 行为才是可优化的部分
- Critique: if draws are random, the only rational optimization is avoiding shared prizes; hit-rate "prediction" is the wrong target.
- Response: the two registered sets are chosen only to avoid popular patterns (Wang et al. 2016). Caveat: the popularity model comes from Dutch data, is unvalidated for Canada, and Quick Picks dilute it.
- 批评：开奖随机时，唯一理性的优化是避免与他人分奖，而不是提高命中率。
- 回应：两组号码只按“避开热门组合”挑选。局限：热门模型来自荷兰数据，未在加拿大验证，且机选彩票会稀释效果。

## 4. Andreas Birk (SmileyNet) — the methodology checklist / 方法学清单
- Critique: same test set for every model, sensible baselines, exact statistics, multiplicity correction, no claims beyond evidence.
- Response: seven models share one rolling-origin protocol with hyperparameters fixed in advance; all reported; Holm across models; leakage and selection-bias failure modes demonstrated on the same data (leaky "hot numbers" reach 1.92 matches/draw vs 0.97 expected).
- Open point: data were collected automatically from an aggregator; 10 of 205 draws verified independently.
- 批评：所有模型用同一测试集、基线合理、统计精确、做多重校正、结论不超出证据。
- 回应：7 个模型同一滚动协议、超参数事先固定、全部报告、Holm 校正；并在同一数据上演示了数据泄漏和挑选偏差（泄漏版“热号”每期命中 1.92 个，理论期望 0.97 个）。
- 未解决：数据由程序从聚合网站自动整理，205 期中独立核对了 10 期。
