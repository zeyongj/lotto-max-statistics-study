"""Seed re-rolling on the full history (v2): the uniform random strategy rerun with 50 seeds
on the 724 pre-registered test draws. Usage: python3 -I tiebreak_v2.py <draws.csv> <out.json>"""
import os, sys, json, numpy as np
from scipy.stats import hypergeom
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lottomax as L
e50, e52 = L.load(sys.argv[1]); X50, X52 = L.to_matrix(e50, 50)[50:], L.to_matrix(e52, 52)[20:]
tots = []
for seed in range(50):
    r = np.random.default_rng(seed); tot = 0
    for X, N in ((X50, 50), (X52, 52)):
        picks = np.argsort(r.random((len(X), N)), axis=1)[:, :7]
        tot += int(np.take_along_axis(X, picks, axis=1).sum())
    tots.append(tot)
dist = np.array([1.0])
for X, N in ((X50, 50), (X52, 52)):
    pmf = hypergeom(N, 7, 7).pmf(np.arange(8))
    for _ in range(len(X)): dist = np.convolve(dist, pmf)
best = max(tots); n = len(X50) + len(X52)
out = {"n_test_draws": n, "expected_total": round(len(X50) * 0.98 + len(X52) * 49 / 52, 1),
       "min_total": min(tots), "median_total": float(np.median(tots)), "max_total": best,
       "naive_p_of_best_seed": float(dist[best:].sum())}
json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps(out, indent=1))
