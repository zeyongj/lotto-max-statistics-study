# Review rounds and changes / 评审轮次与修改记录

Imagined reviewers (our reading of their published standards, not their opinions): Jeffrey Rosenthal; Christian Genest & Richard Lockhart; Sigrid Suetens & Jean-Robert Tyran; Andreas Birk.

## Round 1 (first full draft, 2026-12-22)
| Reviewer | Objection | Change |
| --- | --- | --- |
| Rosenthal | A draw audit cannot detect insider fraud; "no evidence" ≠ "fair". | Scoped claims to draws; added power simulation (`code/power.py`); stated that claim data are not public. |
| Genest/Lockhart | Naive chi-square is wrong without replacement. | All global p-values by Monte Carlo under the exact sampling scheme; GLS scaling reported; pairs tested; Holm. |
| Suetens/Tyran | Hit-rate prediction is the wrong target; payout is the lever. | Picks chosen only to avoid popular patterns; caveat that the popularity model is unvalidated in Canada. |
| Birk | Same test set, sensible baselines, multiplicity, no over-claiming. | Rolling-origin protocol, fixed hyperparameters, all 7 models reported, Holm; leakage/selection demo (`code/leakage_demo.py`). |
| Coordinator check | Paper should centre on audit and method critique (Leo agreed). | Reframed title, abstract and sections. |

## Round 2 (after Leo's comments and a second critique)
| Source | Objection | Change |
| --- | --- | --- |
| Leo | Lotto Max is national; BC-only is too narrow. | Review §2.2 and the paper now cover all five operators (BCLC, WCLC, OLG, Loto-Québec, Atlantic Lottery); added Ontario Ombudsman 2007 and Rosenthal's 2007 Nova Scotia report; no public claim data found for any operator. |
| Genest/Lockhart | BH across per-number tests assumes positive dependence; triples not tested. | Added exact Monte Carlo max-|z| test across numbers and the c=3 triple X² (now 8 tests per era, 16 total; all Holm p = 1.0). |
| Birk | Reproducibility. | Found that per-model seeds used Python's randomized `hash()`; replaced with `zlib.crc32`; verified two runs give identical output. Backtest numbers changed slightly (best p 0.238 → 0.184); conclusions unchanged. |
| Birk | Sensitivity to arbitrary choices. | Added tie-break sensitivity over 50 seeds (`code/tiebreak_sensitivity.py`): a purely random strategy ranges 122–180 total matches; its best seed gives naive p ≈ 0.003. Reported as a third way to manufacture "skill". |
| Rosenthal / coordinator | Data provenance thin. | Independent cross-check raised from 10 to 22 draws; all 22 match. Extension to 2019–2024 attempted; no accessible bulk source; listed as main limitation. |
| Coordinator | Expected matches 0.98? | 0.967 is the pooled expectation: 103 draws at 49/50 and 52 draws at 49/52. Clarified in Table 2 caption. |

## Remaining objections (not fixable with public data)
- 183 of 205 draws rest on one aggregator; no official bulk archive reachable.
- No draws before 2025 → low power for small biases.
- Insider-claim audit needs FOI or regulator data from the five operators.
- Popularity model borrowed from Dutch data; no Canadian ticket data.

剩余问题：数据主要来自一个聚合网站；2025 年前的数据未取得，检验功效有限；领奖审计需要通过信息公开申请从五家彩票公司拿数据；热门号码模型来自荷兰数据，未在加拿大验证。

## Round 3 (full history, new models, rule change, regional claim)
| Source | Objection | Change |
| --- | --- | --- |
| Coordinator / Rosenthal | 205 draws is thin; extend to the 2019 start of 7-of-50. | Built `data/lotto_max_7of50_7of52_2019-05-14_2026-12-18.csv` (794 draws) from lottizen.com year archives, two user-supplied tables and lotteryguru; every year 2023–2026 matched lottizen exactly. |
| Reconciliation | User table 1 disagreed with the archive. | Found a 39-draw block (2022-09-27 to 2023-02-07) of wrong numbers (7/7 checked against a third source side with the archive) and 5 single-number differences (1 resolved for the archive by a third source, 3 where a third source sides with the user table, 1 unresolved). Archive values kept per Leo's choice of reference; disputed rows flagged in the `note` column. |
| Leo / coordinator | Rerun all models and propose new ones. | Pre-registered v2 (`reports/preregistration_v2.md`) before running; added `drift_bayes` (discounted Beta–Binomial) and `antipop_ev`, plus a drift block test in the audit. 724 test draws; no model beats chance (best exact p = 0.12; all Holm ≥ 0.98). Audit: all 18 tests Holm p = 1.0. |
| Leo | April 2026 rule change. | Paper §3: price, lines, prize fund (48% both formats), tiers, recomputed odds (match official figures); format treated as a structural break; all models within-format. |
| Leo | "Most jackpots go to Ontario". | Paper §8: true in raw counts (Ontario is 39.1% of population); 2024's 11/≥15 gives naive p ≈ 0.008 but ≈ 0.10 after correcting for picking the record year; the proper sales-share test is impossible with public data. |
| Birk | Power of the null. | Power on 722 draws: 0.62 for one number at 1.5× weight, 0.23 at 1.3×. Minimum detectable backtest lift 0.11 matches/draw. |

## Round 4 (reproductions, journal format, title)
| Source | Objection | Change |
| --- | --- | --- |
| Coordinator (as a referee) | The paper reads as a strong course paper; the step up is a methodological critique of published prediction claims. | Searched for deep-learning lottery prediction studies with positive claims and enough detail to rerun; found 4. Reproduced 3 (Polanitzer 2022, 2023; Nkomozake 2024) under the original and a clean protocol; 1 (Alghoul & Abu-Naser 2023) cannot be reproduced from its text. New paper §7 and `reports/reproductions.md`. |
| Birk | Claim a flaw only where the paper shows it. | Each flaw is quoted from the study's text or code; leakage in Polanitzer (2022) is inferred from the article's own array shapes and labelled as an inference; the CDM's one-vs-21-combination scoring is reported as "could not determine". |
| Genest/Lockhart | Synthetic data are not the original data. | Original files could not be downloaded from our environment; synthetic draws are exact fair draws of the same game and size, i.e. the null itself, and the same code was also run on 722 real Lotto Max draws. Scripts accept the original files unchanged. |
| Birk | Faithfulness of the reproduction. | Architecture, optimizer, loss, metric, batch and window copied from the articles; unreported widths taken from the 2023 article. Mega Millions trained 600 of the article's 2,400 epochs (compute); stated in the paper. |
| Leo | Target a statistics journal. | Rewritten for *The American Statistician* in the ASA LaTeX template: 200-word abstract, 6 keywords not in the title, blinding switch, disclosure and data-availability statements, supplementary-material list, agsm author-year references, ≤ 25 pages. ACL version archived in `archive/acl-format/`. |
| Leo | Title too long. | "Auditing Lotto Max: Fair Draws and Manufactured Predictive Skill"; alternatives: "Can Lotto Max Be Predicted? A Reproducible Audit", "How Evaluation Errors Fake Skill in Lottery Prediction". |

## Round 5 (full read-through as a referee)
| Issue found | Change |
| --- | --- |
| Abstract: an unescaped % cut off the second half of the abstract in the PDF | Fixed; abstract complete (196 words). |
| Abstract said lifts above 0.11 are "ruled out" (that figure is the 80%-power detectable lift) | Now: every 95% interval excludes lifts above 0.10 matches per draw (Table 3). |
| Errors demo came after the reproductions that it explains | Sections swapped: §7 shows the errors on fair data, §8 finds them in published work. |
| Mega Millions held-out matches below chance (0.28 vs 0.35) not discussed | Added: lower-tail p ≈ 0.006, single run, cannot be anti-skill because draws are independent. |
| Table 3 caption did not define "lift" or the missing ΔLS for antipop_ev | Defined. |
| Missing space before "Birk (2024)"; reference title casing (Ontario, Interprovincial); Rosenthal 2007 printed "Technical report" twice; OLG citation order | Fixed. |

## Round 6 (Leo's picks from the round-5 list)
| Item | Change |
| --- | --- |
| Peer-reviewed reproduction target | Searched English, Chinese and Korean sources; found one peer-reviewed deep-learning paper with a positive claim: Gao (2022), *Microcomputer Applications* 38(3), Keras network for Super Lotto. Full text unreachable; reproduced as closely as the abstract allows, in-sample vs rolling. Search protocol described in §8. |
| Figures | Figure 1: power curves for both formats (`code/power_curve.py`). Figure 2: reproductions, matches relative to chance under both protocols (`code/make_figures.py`). |
| One dataset throughout | Evaluation-error demo (§7) and seed re-rolling rerun on the 724 pre-registered test draws (`code/leakage_demo_v2.py`, `code/tiebreak_v2.py`). |
| Seeds | Two more seeds for the BiLSTM on real Lotto Max. |
| Registered picks | Moved from the paper body to the supplementary-material list. |
| Ontario | Compressed to one paragraph. |
| Review | Two paragraphs shortened; Wikipedia replaced by OLG's 2009 launch release. |
