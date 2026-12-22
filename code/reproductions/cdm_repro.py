"""Reproduction of the Compound-Dirichlet-Multinomial (CDM) predictor and the pick-3
'3-strategy' in Nkomozake (2024, arXiv:2403.12836), on synthetic fair Vermont Pick 3 draws
(5,844 draws, the size the paper reports; the real file could not be downloaded here).

Paper, eq. 27: Pred_j = M (alpha_j + n_j) / sum_k (alpha_k + n_k), n_j = column totals of the
previous n rows. With the method-of-moments estimate alpha_j = n_j / n (eq. 30) this is
proportional to n_j, i.e. the prediction ranks digits by past frequency ('hot' numbers).
How the paper lays out a pick-3 draw as a matrix is not stated; we use one 10-column count
matrix per position (digit 0-9), predict each position's most likely digit, and score
  * exact straight hits with 1 predicted combination per draw, and
  * hits with 21 consecutive combinations centred on it (the paper's maximum per player).
Two protocols: in-sample (counts from ALL draws, the reading the paper's text suggests) and
out-of-sample (counts from earlier draws only).
"""
import json, sys
import numpy as np
from scipy.stats import poisson, binom

def run(seed=20263, n=5844):
    rng = np.random.default_rng(seed)
    D = rng.integers(0, 10, size=(n, 3))
    def predict(counts):
        alpha = counts / max(counts.sum(1, keepdims=True).max(), 1)   # MoM, any positive scale
        post = alpha + counts
        return np.argmax(post, 1)                                       # = argmax counts
    res = {}
    full = np.stack([np.bincount(D[:, p], minlength=10) for p in range(3)])
    cum = np.zeros((3, 10))
    hits = {"in_sample_1": 0, "in_sample_21": 0, "out_of_sample_1": 0, "out_of_sample_21": 0}
    for t in range(n):
        draw = int(D[t, 0] * 100 + D[t, 1] * 10 + D[t, 2])
        for tag, counts in (("in_sample", full), ("out_of_sample", cum)):
            c = predict(counts); combo = int(c[0] * 100 + c[1] * 10 + c[2])
            hits[tag + "_1"] += int(draw == combo)
            hits[tag + "_21"] += int(abs(((draw - combo + 500) % 1000) - 500) <= 10)
        for p in range(3):
            cum[p, D[t, p]] += 1
    for k, v in hits.items():
        m = 1 if k.endswith("_1") else 21
        e = n * m / 1000
        res[k] = dict(hits=v, expected=e, p_one_sided=float(binom.sf(v - 1, n, m / 1000)))
    # the paper's own Table 4: 10 jackpot draws in 5,844
    res["paper_table4_if_1_combo_per_draw"] = dict(hits=10, expected=5.844, p_one_sided=float(poisson.sf(9, 5.844)))
    res["paper_table4_if_21_combos_per_draw"] = dict(hits=10, expected=122.7, p_lower=float(poisson.cdf(10, 122.7)))
    # expected value of the 3-strategy under a fair draw: $1 straight ticket pays $500 w.p. 1/1000
    res["ev_per_dollar"] = 500 / 1000
    res["ev_note"] = ("Every ticket returns $0.50 per $1 in expectation; any staking or doubling plan is a sum "
                      "of such tickets, so its expected loss is 50% of total spend (optional stopping).")
    return res

if __name__ == "__main__":
    out = run(); path = sys.argv[1] if len(sys.argv) > 1 else "cdm_repro.json"
    json.dump(out, open(path, "w"), indent=1); print(json.dumps(out, indent=1))
