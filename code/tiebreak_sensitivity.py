"""Sensitivity of backtest totals to random tie-breaking (50 seeds). Usage: python3 -I tiebreak_sensitivity.py <draws.csv>"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lottomax as L
e50, e52 = L.load(sys.argv[1]); X50, X52 = L.to_matrix(e50, 50), L.to_matrix(e52, 52)
out = {}
for name, fn in L.MODELS.items():
    tots = []
    for seed in range(50):
        r = np.random.default_rng(seed); tot = 0
        for X, N, start in ((X50, 50, 30), (X52, 52, 20)):
            for t in range(start, len(X)):
                sc, _ = fn(X[:t], N, r); tot += int(X[t][np.argsort(-sc)[:7]].sum())
        tots.append(tot)
    out[name] = (min(tots), float(np.median(tots)), max(tots))
    print(name, out[name], flush=True)
print("expected 149.94 over 155 draws")
