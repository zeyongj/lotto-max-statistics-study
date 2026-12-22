# Lotto Max statistics study / Lotto Max 统计研究

**Statistics study only. Nothing here is guidance on buying lottery tickets.**
**本仓库仅用于统计学学习研究，不构成任何购买彩票的建议。**

## Findings / 结论
- **Data:** 794 Lotto Max draws, 2019-05-14 to 2026-12-18 (722 in 7-of-50, 72 in 7-of-52 since 2026-04-14), reconciled against the lottizen.com archive; reconciliation found a 39-draw block of wrong numbers in one source.
- **Randomness audit:** 9 tests per format (singles, pairs, triples, order statistics, serial overlap, runs, sum, max single-number deviation, drift) with Monte Carlo nulls; all Holm-adjusted p = 1.0. Power: 0.62 to flag one number drawn 1.5× as often (722 draws).
- **Prediction control (pre-registered):** 9 models incl. a Bayesian drift model and an anti-popularity picker, 724 held-out draws; none beats random (best exact p = 0.12; every 95% CI for lift includes 0; all worse than uniform on log score). Lifts above ~0.11 matches/draw are ruled out.
- **Evaluation errors:** leakage, best-of-many selection and seed re-rolling each manufacture "significant" skill on fair data.
- **"Most jackpots go to Ontario":** true in raw counts, expected from Ontario's 39.1% population share; not testable against sales share with public data.
- **April 2026 change:** $6 for 4 lines of 7/52; 48% of sales to prizes in both formats; odds recomputed (Table 1 of the paper).
- **Reproductions of published prediction claims:** four claims (one peer-reviewed Chinese journal article, two BiLSTM tutorials with full code, one arXiv CDM model) each look skilful under their own protocol, where the evaluated draws were training targets, and match chance under a time-ordered split. The same BiLSTM code on real Lotto Max: 1.57 vs 0.95 matches/draw in-sample (p ≈ 2×10⁻¹⁶), 0.94 vs 0.95 held out (p = 0.56). A reported 95.5% "accuracy" is Keras categorical accuracy on training data (we get 95% in-sample, 22% held out). One journal article could not be reproduced from its text. See `reports/reproductions.md`.
- **Insider-claim audit (Rosenthal style):** not possible for any of the five operators; no public retailer prize-claim data.
- **Registered sets for 2026-12-22:** A = 32 38 40 43 47 49 52; B = 25 35 37 40 42 46 48 (least-popular sets; no predictive edge; 1 in 133,784,560 per line for 7/7).

- **数据：** 2019-05-14 至 2026-12-18 共 794 期，已与 lottizen.com 逐期核对；发现一份来源有连续 39 期整段错误。
- **公平性审计：** 两种格式各 9 项检验，全部无异常。
- **预测对照（预注册）：** 9 个模型（含贝叶斯漂移模型、反热门选号）在 724 期样本外开奖上都没有胜过随机。
- **评估错误：** 数据泄漏、挑最优、换随机种子都能制造“显著”的假预测力。
- **复现已发表的预测说法：** 四篇（一篇中文期刊论文、两篇带完整代码的 LSTM 教程、一篇 arXiv 论文）按原文的评估方法都显得“很准”，但被评估的开奖其实就在训练数据里；严格按时间拆分后全部等于随机。
- **“大奖多在安省”：** 按次数确实最多，但安省人口占全国 39.1%，本就应该最多；按销售占比检验所需数据不公开。
- **12 月 22 日登记的两组号码：** 只为避开热门组合，没有预测优势。

## Layout / 目录
| Path | Contents |
| --- | --- |
| `paper/main.pdf` | Paper for *The American Statistician*, double-anonymous submission version (ASA template) |
| `paper/main_author.pdf` | Same paper with the author's name |
| `paper/` | LaTeX source: `main.tex`, `previous_work_body.tex`, `refs.bib`; self-contained, compiles on Overleaf as uploaded (pdfLaTeX) |
| `archive/acl-format/` | Earlier ACL-format paper and review, kept for reference |
| `code/reproductions/`, `results/reproductions/` | Reproductions of published lottery-prediction claims, original and clean protocols |
| `reports/reproductions.md` | Per-paper reproduction notes with quoted passages |
| `review/previous_work.pdf`, `review/previous_work.tex` | Previous Work review, same ASA style (English); its body is `paper/previous_work_body.tex` |
| `review/previous_work_zh.md` | 中文翻译 |
| `reports/mentor_review.md` | Self-review from four researchers' perspectives (EN/中文) |
| `reports/review_rounds.md` | Review rounds: each objection and what changed |
| `code/tiebreak_sensitivity.py` | Tie-break sensitivity → `results/tiebreak_sensitivity.txt` |
| `code/lottomax.py` | Audit, backtest, picks → `results/results.json` |
| `code/power.py`, `code/power_v2.py` | Power simulations → `results/power.txt`, `results/v2/power.txt` |
| `code/build_notebooks.py` | Rebuilds the three notebooks |
| `code/make_figures.py`, `code/power_curve.py` | Figures 1–2 (`paper/fig_*.pdf`) |
| `code/leakage_demo_v2.py`, `code/tiebreak_v2.py` | Evaluation-error demos on the full history → `results/v2/` |
| `code/leakage_demo.py` | Leakage and selection-bias demo → `results/leakage_demo.json` |
| `data/lotto_max_7of50_7of52_2019-05-14_2026-12-18.csv` | Reconciled full history (main analysis) |
| `data/` | Raw source files and `SOURCES.md` (provenance, retrieval dates, cross-checks, disputed rows) |
| `reports/preregistration_v2.md` | Pre-registered v2 protocol |
| `results/v2/` | Full-history results (main) ; `results/` = first 2025–2026 run |
| `notebooks/` | Colab notebooks (see below) |
| `verification/` | Registered sets and post-draw scoring |

## Colab notebooks / Colab 笔记本
Each notebook is self-contained: it writes `lottomax.py` and the full 794-draw CSV into the Colab session, so nothing else is needed.
每本笔记本都自带代码和完整数据，打开即可运行。

| Notebook | What it shows |
| --- | --- |
| [01 Randomness audit](https://colab.research.google.com/github/zeyongj/lotto-max-statistics-study/blob/main/notebooks/01_randomness_audit.ipynb) | 18 fairness tests across both formats, plus power |
| [02 Prediction models vs random](https://colab.research.google.com/github/zeyongj/lotto-max-statistics-study/blob/main/notebooks/02_prediction_models_vs_random.ipynb) | All 9 models side by side with the random baseline (~3 min) |
| [03 How evaluation errors fake skill](https://colab.research.google.com/github/zeyongj/lotto-max-statistics-study/blob/main/notebooks/03_evaluation_errors_demo.ipynb) | Leakage and best-of-many selection on fair data |

The models are shown next to a uniform random baseline on purpose: none of them predicts better than random. Because this repository is private, Colab asks you to grant it access to your private GitHub repositories the first time (tick "Include private repos"); alternatively upload the `.ipynb` file via File → Upload notebook.
这些模型都和随机基线并列展示，因为没有一个比随机更准。仓库是私有的，第一次在 Colab 打开时需要授权 Colab 访问你的私有 GitHub 仓库（勾选 "Include private repos"），或者直接通过“文件 → 上传笔记本”打开 `.ipynb`。

## Reproduce / 复现
```
pip install numpy scipy
python3 code/lottomax.py data/lotto_max_7of50_7of52_2019-05-14_2026-12-18.csv results/v2   # main run (~3 min)
python3 code/lottomax.py data/lotto_max_draws_raw.csv results   # first run, 2025–2026 only
python3 code/power.py
python3 code/leakage_demo.py data/lotto_max_draws_raw.csv results/leakage_demo.json
```
All runs are seeded.

Paper / 论文: `cd paper && pdflatex main && bibtex main && pdflatex main && pdflatex main` (TeX Live 2023 builds it with no errors or overfull boxes). On Overleaf, upload the whole `paper/` folder and compile `main.tex` with pdfLaTeX. `main.tex` is set to the double-anonymous version (`\newcommand{\blind}{1}`); set it to `0` for the version with the author's name. The standalone review: `cd review && TEXINPUTS=../paper//: BIBINPUTS=../paper: pdflatex previous_work` (then bibtex and pdflatex twice, same variables).

Reproductions / 复现: `pip install tensorflow-cpu scikit-learn scipy`, then `python3 code/reproductions/bilstm_repro.py israel synthetic 300 20260 out.json` (also `megamillions`, or `lottomax data/<csv>`), and `python3 code/reproductions/cdm_repro.py out.json`.

Analysis and drafting assisted by Claude (Anthropic).
