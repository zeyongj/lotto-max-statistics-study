import json, sys, copy
import os; root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lib=open(f'{root}/code/lottomax.py').read()
csv=open(f'{root}/data/lotto_max_7of50_7of52_2019-05-14_2026-12-18.csv').read()
def md(t): return {"cell_type":"markdown","metadata":{},"source":t}
def code(t): return {"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":t}
setup=[
 md("**Statistics study only. Nothing here is guidance on buying lottery tickets.**  \n**仅用于统计学学习研究，不构成任何购买彩票的建议。**\n\nThis notebook is self-contained: the next two cells write the analysis library and the draw data (794 Lotto Max draws, 2019-05-14 to 2026-12-18, reconciled; source and cross-checks in `data/SOURCES.md`)."),
 code("!pip -q install numpy scipy"),
 code("%%writefile lottomax.py\n"+lib),
 code("%%writefile lotto_max_draws.csv\n"+csv),
 code("import importlib, json, math, numpy as np\nimport lottomax as L\nimportlib.reload(L)\ne50, e52 = L.load('lotto_max_draws.csv')\nX50, X52 = L.to_matrix(e50, 50), L.to_matrix(e52, 52)\nprint('E50 (7 of 50):', len(e50), 'draws', e50[0][0], '->', e50[-1][0])\nprint('E52 (7 of 52):', len(e52), 'draws', e52[0][0], '->', e52[-1][0])"),
]
nb1=setup+[
 md("## Randomness audit / 公平性审计\nEight global tests per format, Monte Carlo nulls under exact sampling without replacement (5,000 simulated fair histories), Holm correction. Takes about 1–2 minutes."),
 code("rng = np.random.default_rng(L.SEED)\nfor era, X, N in (('E50', X50, 50), ('E52', X52, 52)):\n    a = L.audit(X, N, rng)\n    print(era, 'T =', a['T'])\n    for k, v in a['tests'].items():\n        print(f\"  {k:18s} stat={v['stat']:>10}  p_mc={v['p_mc']:.3f}  holm={a['holm_adjusted'][k]:.3f}\")"),
 md("## Power: what could these tests detect? / 功效\nOne number given weight *w* (drawn more often); power of the single-number test at α = 0.05."),
 code("from scipy import stats\ndef sim(rng, T, N, w):\n    g = np.log(w)[None, :] - np.log(-np.log(rng.random((T, N))))\n    idx = np.argsort(-g, axis=1)[:, :7]; X = np.zeros((T, N)); np.put_along_axis(X, idx, 1, axis=1); return X\nrng = np.random.default_rng(1)\nfor T, N in ((722, 50), (72, 52)):\n    for lift in (1.2, 1.5, 2.0, 3.0):\n        w = np.ones(N); w[0] = lift; hits = 0; R = 1000\n        for _ in range(R):\n            c = sim(rng, T, N, w).sum(0); e = T*7/N; x2 = ((c-e)**2/e).sum()\n            hits += stats.chi2.sf((N-1)*x2/(N-7), N-1) < 0.05\n        print(f'T={T} N={N} weight={lift}: power={hits/R:.2f}')"),
]
nb2=setup+[
 md("## Prediction control: 9 models vs. the random baseline / 预测对照：9 个模型与随机基线\nPre-registered (reports/preregistration_v2.md). Rolling origin: each target draw is predicted only from earlier draws in the same format; hyperparameters fixed in advance. Exact one-sided test on total matches; log score vs. uniform. **No model is expected to beat random for a fair draw, and none does.** 公平开奖下任何模型都不应胜过随机，回测结果也是如此。"),
 code("rng = np.random.default_rng(L.SEED)\nbt = {era: L.backtest(X, N, start, rng) for era, X, N, start in (('E50', X50, 50, 50), ('E52', X52, 52, 20))}\nrows = []\nfor name in L.MODELS:\n    tot = n = 0; mu = 0.0; dist = np.array([1.0]); dls = []\n    for era in ('E50', 'E52'):\n        r, pmf, mu0 = bt[era]\n        tot += sum(r[name]['matches']); n += r[name]['n']; mu += r[name]['n'] * mu0\n        for _ in range(r[name]['n']): dist = np.convolve(dist, pmf)\n        dls += r[name]['dlogscore']\n    rows.append((name, tot / n, mu / n, float(dist[tot:].sum()), float(np.mean(dls))))\nprint(f\"{'model':16s} {'mean':>6s} {'expected':>8s} {'p_exact':>8s} {'dLogScore':>10s}\")\nfor r in rows: print(f'{r[0]:16s} {r[1]:6.3f} {r[2]:8.3f} {r[3]:8.3f} {r[4]:10.3f}')"),
 md("## Picks for the next draw / 下一期号码\nChosen only to avoid popular patterns (Wang et al. 2016). Every set has the same chance: 1 in 133,784,560 per line for 7/7."),
 code("for c, s in L.pick_sets(52, np.random.default_rng(L.SEED + 1)): print(c, 'popularity score', s)"),
]
nb3=setup+[
 md("The demonstrations use the 2025–2026 draws, as in the paper (§7)."),
 code("e50 = [d for d in e50 if str(d[0]) >= '2025-01-01']\nprint(len(e50), 'E50 draws from 2025;', len(e52), 'E52 draws')"),
 md("## How evaluation errors manufacture 'skill' / 评估错误如何制造“预测力”\nSame 'hot numbers' model, evaluated honestly and with look-ahead leakage."),
 code("for era, d, N, start in (('E50', e50, 50, 30), ('E52', e52, 52, 20)):\n    X = L.to_matrix(d, N); h, lf, lw = [], [], []\n    for t in range(start, len(X)):\n        y = X[t].astype(bool)\n        h.append(y[np.argsort(-X[:t].sum(0), kind='stable')[:7]].sum())\n        lf.append(y[np.argsort(-X.sum(0), kind='stable')[:7]].sum())\n        lw.append(y[np.argsort(-X[max(0, t-19):t+1].sum(0), kind='stable')[:7]].sum())\n    print(era, 'expected', round(49/N, 3), '| honest', round(np.mean(h), 3), '| leaky full-sample', round(np.mean(lf), 3), '| leaky window incl. target', round(np.mean(lw), 3))"),
 md("## Selection bias: best of M random strategies / 挑选偏差"),
 code("rng = np.random.default_rng(0)\nT50, T52 = L.to_matrix(e50, 50)[30:], L.to_matrix(e52, 52)[20:]\ndef one():\n    m = 0\n    for X, N in ((T50, 50), (T52, 52)):\n        p = np.argsort(rng.random((len(X), N)), axis=1)[:, :7]; m += np.take_along_axis(X, p, axis=1).sum()\n    return m / (len(T50) + len(T52))\nfor M in (1, 10, 100, 1000): print(f'best of {M:4d}: mean matches {max(one() for _ in range(M)):.3f}  (expected 0.967)')"),
]
for name, cells in (('01_randomness_audit', nb1), ('02_prediction_models_vs_random', nb2), ('03_evaluation_errors_demo', nb3)):
    cells=copy.deepcopy(cells)
    nb={"cells":cells,"metadata":{"colab":{"provenance":[]},"kernelspec":{"name":"python3","display_name":"Python 3"},"language_info":{"name":"python"}},"nbformat":4,"nbformat_minor":5}
    for c in nb['cells']:
        c['source']=c['source'].splitlines(keepends=True)
    json.dump(nb, open(f'{root}/notebooks/{name}.ipynb','w'), indent=1, ensure_ascii=False)
print('ok')
