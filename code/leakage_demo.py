"""How evaluation mistakes manufacture 'skill' on fair lottery data.
Usage: python3 -I leakage_demo.py <draws.csv> <out_json>
(a) look-ahead leakage: frequency model fit on data that include the target draw;
(b) selection bias: report the best of M random strategies without correction."""
import sys, json, math, numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lottomax as L
K = 7
e50, e52 = L.load(sys.argv[1])
out = {}
for era, d, N, start in (("E50", e50, 50, 30), ("E52", e52, 52, 20)):
    X = L.to_matrix(d, N); T = len(X)
    mu0 = K * K / N
    honest, leaky_full, leaky_window = [], [], []
    for t in range(start, T):
        y = X[t].astype(bool)
        c = X[:t].sum(0); honest.append(int(y[np.argsort(-c, kind="stable")[:K]].sum()))
        c = X.sum(0); leaky_full.append(int(y[np.argsort(-c, kind="stable")[:K]].sum()))   # uses all draws incl. future
        c = X[max(0, t - 19):t + 1].sum(0); leaky_window.append(int(y[np.argsort(-c, kind="stable")[:K]].sum()))  # window includes target
    out[era] = {"expected": round(mu0, 3), "honest_hot_alltime": round(np.mean(honest), 3),
                "leaky_hot_fullsample": round(np.mean(leaky_full), 3),
                "leaky_hot_window_incl_target": round(np.mean(leaky_window), 3), "n": T - start}
# (b) selection bias: M random strategies on the 155 test draws, report the max mean
rng = np.random.default_rng(0)
n50, n52 = len(e50) - 30, len(e52) - 20
X50, X52 = L.to_matrix(e50, 50)[30:], L.to_matrix(e52, 52)[20:]
def rand_strategy_mean():
    m = 0
    for X, N in ((X50, 50), (X52, 52)):
        picks = np.argsort(rng.random((len(X), N)), axis=1)[:, :K]
        m += np.take_along_axis(X, picks, axis=1).sum()
    return m / (n50 + n52)
for M in (1, 10, 100, 1000):
    best = [max(rand_strategy_mean() for _ in range(M)) for _ in range(20 if M < 1000 else 5)]
    out[f"best_of_{M}_random_mean_matches"] = round(float(np.mean(best)), 3)
out["expected_mean_matches_pooled"] = round((n50 * 49 / 50 + n52 * 49 / 52) / (n50 + n52), 3)
json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps(out, indent=1))
