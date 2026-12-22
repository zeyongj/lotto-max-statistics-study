"""How evaluation mistakes manufacture 'skill' on fair lottery data (full history, v2).
Usage: python3 -I leakage_demo_v2.py <draws.csv> <out_json>
Same test draws as the pre-registered backtest (burn-in 50 for 7-of-50, 20 for 7-of-52).
(a) look-ahead leakage: 'hot numbers' counted (i) over a 20-draw window that includes the
    target draw, (ii) over the full sample, future draws included; honest = all earlier draws.
(b) selection: report the best of M purely random strategies, no correction.
Exact one-sided p-values: total matches of a 7-number pick against the sum of independent
hypergeometric(N, 7, 7) variables, one per test draw."""
import sys, json, os, numpy as np
from scipy.stats import hypergeom
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lottomax as L
K = 7
def pval(total, n_draws, N):
    pmf = hypergeom(N, K, K).pmf(np.arange(K + 1)); dist = np.array([1.0])
    for _ in range(n_draws): dist = np.convolve(dist, pmf)
    return float(dist[int(total):].sum())
def pooled_p(total, counts):
    dist = np.array([1.0])
    for N, n in counts:
        pmf = hypergeom(N, K, K).pmf(np.arange(K + 1))
        for _ in range(n): dist = np.convolve(dist, pmf)
    return float(dist[int(total):].sum())
e50, e52 = L.load(sys.argv[1]); out = {}
for era, d, N, start in (("E50", e50, 50, 50), ("E52", e52, 52, 20)):
    X = L.to_matrix(d, N); T = len(X); res = {"honest": [], "leaky_window": [], "leaky_full": []}
    for t in range(start, T):
        y = X[t].astype(bool)
        for name, c in (("honest", X[:t].sum(0)), ("leaky_full", X.sum(0)), ("leaky_window", X[max(0, t - 19):t + 1].sum(0))):
            res[name].append(int(y[np.argsort(-c, kind="stable")[:K]].sum()))
    n = T - start; o = {"n": n, "expected": round(K * K / N, 3)}
    for name, v in res.items():
        o[name] = {"mean": round(float(np.mean(v)), 3), "p": pval(sum(v), n, N)}
    out[era] = o
rng = np.random.default_rng(0)
X50, X52 = L.to_matrix(e50, 50)[50:], L.to_matrix(e52, 52)[20:]
n_all = len(X50) + len(X52)
def rand_total():
    m = 0
    for X, N in ((X50, 50), (X52, 52)):
        picks = np.argsort(rng.random((len(X), N)), axis=1)[:, :K]
        m += int(np.take_along_axis(X, picks, axis=1).sum())
    return m
sel = {}
for M in (1, 10, 100, 1000):
    reps = 20 if M < 1000 else 5
    bests = [max(rand_total() for _ in range(M)) for _ in range(reps)]
    b = float(np.mean(bests))
    sel[str(M)] = {"mean_matches_per_draw": round(b / n_all, 3), "naive_p": pooled_p(round(b), [(50, len(X50)), (52, len(X52))])}
out["selection_best_of_M"] = sel
out["expected_pooled"] = round((len(X50) * 49 / 50 + len(X52) * 49 / 52) / n_all, 3); out["n_pooled"] = n_all
json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps(out, indent=1))
