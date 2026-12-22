# Reproductions of published lottery-prediction claims / 已发表彩票预测说法的复现

Statistics study only. Nothing here is guidance on buying lottery tickets.
仅为统计研究，不构成任何购买彩票的建议。

## How the studies were chosen / 选择标准
We looked for studies that report positive results for lottery prediction with deep learning and give enough detail to rerun. Peer-reviewed examples are rare; we found five candidates and could reproduce four. We claim a flaw only where the study's own text or code shows it, and say "could not determine" otherwise.

我们寻找报告了正面结果、并给出足够细节可以复现的深度学习彩票预测研究。同行评审的例子很少；找到 5 篇候选，其中 4 篇可以复现。只有在原文或代码本身能证明时才指出问题，否则写“无法确定”。

| # | Study | Venue | Claim | Reproducible? |
|---|---|---|---|---|
| 1 | Alghoul & Abu-Naser (2023), "Predictive Analysis of Lottery Outcomes Using Deep Learning and Time Series Analysis" | IJEAIS 7(10):1–6 | "Our findings reveal both the promise and limitations of AI in this context" | No: dataset, architecture and metrics not given in the text |
| 2 | Polanitzer (2022), "How to Guess Accurately 3 Lottery Numbers Out of 6 using LSTM Model" | Medium tutorial with full code | "3 number sout of 6 numbers, not bad at all!!!" | Yes |
| 3 | Polanitzer (2023), "Forecasting the Next Winning Numbers in the Texas Lottery 'Mega Millions' Drawing using A Deep Neural Network with TensorFlow's Keras API" | Medium tutorial with full code | "accuracy reaching `95.5%`" | Yes (600 of 2,400 epochs) |
| 4 | Nkomozake (2024), "Predicting Winning Lottery Numbers" | arXiv:2403.12836 | "In total we spent $2400 on tickets and won a total of $6000 and made a profit of $3600." | Yes (model and strategy; data synthetic) |
| 5 | Gao (2022), "Keras神经网络预测大乐透彩票的实现" | Microcomputer Applications 38(3):189–192 (Chinese journal) | "模型预测能提高大乐透彩票的中奖概率" | Partly: from the abstract only |

## Data / 数据
The original files (Israeli Lotto 6/37 since 1968, Texas Lottery Mega Millions, Vermont Pick 3) could not be downloaded from our environment (the hosts refused automated access). We generate fair draws of the same game and length; a fair draw is exactly the null hypothesis, so any apparent skill on these data comes from the protocol. The BiLSTM code is also run on the 722 real Lotto Max 7-of-50 draws. The scripts accept the original files unchanged.

原始数据（以色列 Lotto、德州 Mega Millions、佛蒙特 Pick 3）在我们的环境里无法下载，所以用同样玩法、同样期数的公平随机开奖代替。公平开奖正是零假设，所以在这些数据上出现的任何“预测力”都只能来自评估方法本身。同一套 LSTM 代码也在 722 期真实 Lotto Max 数据上跑了一遍。

## Protocols / 两种协议
- **Original / 原文协议:** scaler and model fitted on every draw, then scored on draws that were training targets (as in the articles). 用全部数据拟合，再在训练时见过的开奖上打分（与原文一致）。
- **Clean / 干净协议:** fitted on the first 80% only; each later draw predicted from the 7 draws before it; random baseline on the same draws; exact hypergeometric test. 只用前 80% 拟合，逐期预测后 20%，与随机基线比较，做精确检验。


## Results / 结果
Matched main numbers per draw against chance (BiLSTM rows) and jackpot hits with 21 combinations per draw (CDM row); exact one-sided p-values. Full outputs: `results/reproductions/*.json`.
每期猜中的主号码数与随机期望对比（LSTM 行），CDM 行为每期 21 注时的头奖命中数；精确单侧 p 值。

| Model | Data | Epochs | Original protocol (matches/draw vs chance) | p | Clean protocol | p | Keras 'accuracy' in-sample / held-out | final training loss |
|---|---|---|---|---|---|---|---|---|
| BiLSTM (2022) | 6/37, 4,047 synth. | 300 | 2.84 vs 0.94 | <10^-300 | 0.93 vs 0.95 | 0.689 | 87% / 16% | 0.035 |
| BiLSTM (2023) | 5/70, 1,896 synth. | 600 | 2.85 vs 0.35 | <10^-300 | 0.28 vs 0.35 | 0.996 | 95% / 22% | 0.010 |
| BiLSTM, same code | Lotto Max, 722 real | 300 | 1.57 vs 0.95 | 2×10^-16 | 0.94 vs 0.95 | 0.556 | 53% / 14% | 0.289 |
| Keras (2022) | Super Lotto, synth. | 200 | 3.03 vs 1.05 | 2×10^-85 | 1.03 vs 1.05 | 0.586 | -- | -- |

CDM row: in-sample 135 hits vs 122.7 expected (p = 0.142); out-of-sample 108 vs 122.7 (p = 0.920). With one predicted combination per draw: 2 hits vs 5.8 expected in both protocols.

## Per-study notes / 逐篇说明

### 1. Alghoul & Abu-Naser (2023), IJEAIS — could not determine / 无法确定
- Text: "Our dataset, obtained from Kaggle, comprises historical lottery draws, and our goal is to develop predictive models that can anticipate future winning numbers."
- The text names no dataset, architecture, split or metric (figures could not be retrieved from our environment). We make no claim about leakage or any other flaw. 正文没有数据集、模型结构、拆分方式和指标，图片在我们的环境里取不到；我们不对其做任何问题判断。

### 2. Polanitzer (2022), Israeli Lotto 6/37 — not peer reviewed; included for reach and full code / 非同行评审，因传播广且有完整代码而纳入
- Claim: "3 number sout of 6 numbers, not bad at all!!!" (24 May 2022 draw).
- Evidence the evaluated draw was a training target: the data have 4,047 records and the training arrays 4,040 windows of 7, so the last window's target is the last record; the article takes "the results of the last 8 Israeli general lottery games" and predicts the last from the other seven ("Now, let's predict the results (i.e., the 6 numbers) of the May 24th, 2022 lottety game based on those 7 games"). This is our inference from the shapes the article prints; no draw is held out in its code. 这是根据文章打印的数组形状推断出来的：最后一个训练窗口的目标就是被“预测”的那一期。
- Reproduction (synthetic 6/37, 4,047 draws, 300 epochs): original protocol: the displayed draw matched 2 numbers in total (0.81 expected by chance); last 20% of the history 2.84 matches/draw vs 0.94 expected (p < 1e-300); clean protocol 0.93 vs 0.95 (p = 0.689). Keras 'accuracy' 87% in-sample vs 16% held-out; final training loss 0.035. 原文协议下看起来“很准”，干净协议下等于随机。

### 3. Polanitzer (2023), Mega Millions — not peer reviewed; included for reach and full code / 非同行评审
- Claims: "accuracy reaching `95.5%` and loss steadily decreasing until we reach `0.0054`"; "So, how good is our model? we will just have to wait and see."
- Evidence: labels built by `for i in range(0, train_rows-window_length)` over the full data (`train = df.copy()`); the nine displayed draws are the last nine rows, so all were training targets. `metrics=['accuracy']` with an MSE loss and a 6-vector output gives Keras categorical accuracy (argmax position agreement), chance ≈ 1/6 on standardized columns; 95.5% means memorized training targets, as does MSE 0.0054 against an irreducible ≈ 1. 训练标签覆盖全部数据，展示的 9 期都是训练目标；Keras 的“accuracy”这里只是比较最大值所在的位置，95.5% 说明模型记住了训练数据。
- Reproduction (synthetic 5/70 + 1/25, 1,896 draws, 600 of 2,400 epochs for compute): original protocol: the nine displayed draws matched 24 numbers in total (3.07 expected by chance); last 20% of the history 2.85 matches/draw vs 0.35 expected (p < 1e-300); clean protocol 0.28 vs 0.35 (p = 0.996). Keras 'accuracy' 95% in-sample vs 22% held-out; final training loss 0.010. 原文协议下看起来“很准”，干净协议下等于随机。

### 4. Same BiLSTM code on real Lotto Max (722 draws, 7 of 50) / 同一代码用于真实 Lotto Max
- original protocol: the last displayed draw matched 3 numbers in total (0.98 expected by chance); last 20% of the history 1.57 matches/draw vs 0.95 expected (p = 1.7e-16); clean protocol 0.94 vs 0.95 (p = 0.556). Keras 'accuracy' 53% in-sample vs 14% held-out; final training loss 0.289. 原文协议下看起来“很准”，干净协议下等于随机。

- Two further seeds: seed 20263: 1.53 vs 0.97 on training draws, 0.91 vs 0.97 on unseen draws (p = 0.799); seed 20264: 1.41 vs 0.97 on training draws, 0.83 vs 0.95 on unseen draws (p = 0.961).

### 5. Nkomozake (2024), arXiv:2403.12836 — CDM model and "3-strategy"
- Claims: "We then use this model to predict winning numbers for the 6-number, 5-number, pick-4 and pick-3 lottery games."; "In total we spent $2400 on tickets and won a total of $6000 and made a profit of $3600."
- Method: with the method-of-moments estimate α̂_j = n_j/n, eq. 27's predictive mean is proportional to n_j, i.e. the most frequent digits. Testing: the code "compares the numbers predicted by the (CDM) model (27) for each historical draw" "with the actual winning numbers for that draw", with parameters from the same history (in-sample).
- Table 4 reports 10 jackpot hits in 5,844 Vermont Pick 3 draws. Whether these used 1 or 21 combinations per draw: could not determine. If 1: chance 5.8, P(≥10) = 0.074. If 21: chance 122.7.
- Expected value: a $1 straight ticket pays $500 with probability 1/1000, i.e. $0.50 per $1; any staking plan of such tickets loses 50% of total stake in expectation. The $3,600 "profit" is the case where the win lands in the plan's last stage. 每买 1 加元平均拿回 0.5 加元，任何加注方案的期望都是亏一半。

### 6. Gao (2022), Microcomputer Applications 38(3):189–192 — peer-reviewed (Chinese journal); full text not reachable / 中文期刊论文，全文无法获取
- Abstract (Chinese, verbatim): "实现了一个多输入、多输出的模型，输入的是7个号码的时间序列，输出则是每个位置出现某个球的概率，并将最近的100期开奖数据作为样本数据进行实验训练，再建立基线模型进行对比，通过实验对比发现模型预测能提高大乐透彩票的中奖概率。"
- What the abstract does not give: layer sizes, window, epochs, how the baseline was built, and what was tested on. Could not determine whether the comparison was in-sample. 摘要没有给出网络规模、窗口、训练轮数和测试方式，无法确定是否在训练数据上比较。
- Our closest reproduction (synthetic Super Lotto 5/35 + 2/12; window 10, LSTM(64), 7 softmax heads, 200 epochs): scored on its own 100 training draws, 3.03 matched numbers per draw vs 1.05 expected (p ≈ 2e-85); refitted on the 100 draws before each of 120 later draws and scored on the next, 1.03 (p = 0.586); random pick on the same draws 1.09. 在训练数据上显得很准，逐期用新数据检验就等于随机。

## What the reproductions show / 结论
No error was found in the networks themselves. Every apparent success came from the evaluation: draws scored after being used for training, a metric that measures the shape of the data, and an in-sample count presented as a forecast.
模型本身没发现错误；所有“成功”都来自评估方式：在训练过的数据上打分、用一个只反映数据形状的指标、把样本内计数当成预测。
