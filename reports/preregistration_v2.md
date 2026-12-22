# Pre-registration, analysis v2 (written 2026-12-22 before running v2)

Data: `data/lotto_max_7of50_7of52_2019-05-14_2026-12-18.csv`, 794 draws (E50: 722 draws, 2019-05-14 to 2026-04-10; E52: 72 draws from 2026-04-14). Main numbers only unless stated.

## Audit (H0: every draw is a uniform random 7-subset, independent across draws)
Per era, eight statistics from v1 plus one new one, all with 5,000-history Monte Carlo nulls, Holm within era:
9. **Drift (block X²)**: split the era into B = 8 consecutive blocks; for each number, Pearson X² of its block counts against its own era mean; sum over numbers. Targets slowly varying per-number bias (a worn ball set or machine fault).
Decision: reject fairness for an era if any Holm-adjusted p < 0.05.

## Prediction control
Rolling origin; burn-in 50 draws (E50) and 20 draws (E52); 724 test draws. Hyperparameters fixed here:
- v1 models unchanged (uniform, hot20, cold20, overdue, dirichlet_eb, markov_lag1, logit_features), except logit_features trains on the most recent 200 draws (compute budget).
- **drift_bayes (new):** per-number discounted Beta–Binomial; prior Beta(7, N−7) scaled to 1 draw; discount λ chosen at each step by one-step-ahead predictive log-likelihood on the training history from the grid {0.90, 0.95, 0.98, 0.99, 0.995, 1.0}; pick = top-7 posterior means. λ = 1 recovers a static model.
- **antipop_ev (new):** pick the least popular 7-set under the v1 popularity heuristic (Wang et al. 2016 patterns) among 20,000 random candidates per draw. Its hit rate must equal chance by construction; its claimed benefit (smaller prize sharing) cannot be measured without ticket data and is not tested.
Primary metric: total matched numbers vs. the exact hypergeometric-sum null (one-sided). Secondary: Bernoulli log score vs. uniform (one-sided t). Holm across the 9 non-uniform models. Success for any model = Holm-adjusted p < 0.05 on the primary metric.
Expected result under H0: no model succeeds.
