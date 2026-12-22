"""Power curves of the single-number test (Genest-scaled X^2 at the 5% level) for one number
drawn with weight w, via Gumbel top-k sampling. Usage: python3 -I power_curve.py <out.json>"""
import sys, json, numpy as np
from scipy import stats
def sim(rng, T, N, w):
    g = np.log(w)[None, :] - np.log(-np.log(rng.random((T, N)))); idx = np.argsort(-g, axis=1)[:, :7]
    X = np.zeros((T, N)); np.put_along_axis(X, idx, 1, axis=1); return X
rng = np.random.default_rng(3); out = {}
for label, T, N, grid in (("E50", 722, 50, [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.8, 2.0, 2.5, 3.0]),
                          ("E52", 72, 52, [1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0])):
    res = []
    for w0 in grid:
        w = np.ones(N); w[0] = w0; R = 2000; hits = 0
        for _ in range(R):
            c = sim(rng, T, N, w).sum(0); e = T * 7 / N; x2 = ((c - e) ** 2 / e).sum()
            hits += stats.chi2.sf((N - 1) * x2 / (N - 7), N - 1) < 0.05
        res.append([w0, hits / R])
    out[label] = {"T": T, "N": N, "curve": res}
json.dump(out, open(sys.argv[1], "w"), indent=1); print(json.dumps(out))
