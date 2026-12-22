"""Lotto Max randomness audit, prediction backtest, and next-draw picks.

Usage:  python3 -I lottomax.py <draws.csv> <out_dir>

Everything is seeded and reproducible. Main numbers only, unless noted.
Era E50: 7 of 1..50 (draws up to 2026-04-10). Era E52: 7 of 1..52 (from 2026-04-14).
"""
import csv, json, math, sys, zlib, datetime as dt
from itertools import combinations
import numpy as np
from scipy import stats

K = 7
SEED = 20261222
BURN50 = int(__import__("os").environ.get("BURN50", "50"))
CUTOVER = dt.date(2026, 4, 14)


# ----------------------------------------------------------------------------- data
def load(path):
    rows = list(csv.DictReader(open(path)))
    out = []
    for r in rows:
        d = dt.date.fromisoformat(r["date"])
        m = sorted(int(r[f"n{i}"]) for i in range(1, 8))
        out.append((d, m, int(r["bonus"])))
    out.sort(key=lambda x: x[0])  # chronological
    e50 = [x for x in out if x[0] < CUTOVER]
    e52 = [x for x in out if x[0] >= CUTOVER]
    return e50, e52


def to_matrix(draws, N):
    X = np.zeros((len(draws), N), dtype=np.int8)
    for t, (_, m, _) in enumerate(draws):
        X[t, np.array(m) - 1] = 1
    return X


def sim_history(rng, T, N):
    """T fair draws of 7 from N (argsort of uniforms = uniform random subset)."""
    idx = np.argsort(rng.random((T, N)), axis=1)[:, :K]
    X = np.zeros((T, N), dtype=np.int8)
    np.put_along_axis(X, idx, 1, axis=1)
    return X


# ----------------------------------------------------------------------------- audit statistics
def stat_singles(X):
    """Pearson X^2 on single-number counts (Genest et al. 2002, c=1)."""
    T, N = X.shape
    e = T * K / N
    c = X.sum(0)
    return float(((c - e) ** 2 / e).sum())


def stat_pairs(X):
    """Pearson X^2 on all pair counts (c=2)."""
    T, N = X.shape
    C = X.T.astype(np.int32) @ X.astype(np.int32)
    iu = np.triu_indices(N, 1)
    o = C[iu]
    e = T * (K * (K - 1)) / (N * (N - 1))
    return float(((o - e) ** 2 / e).sum())


def order_stats(X):
    """Sorted 7-tuple per draw."""
    return np.sort(np.argsort(-X, axis=1, kind="stable")[:, :K] + 1, axis=1)


def stat_overlap(X, lags=range(1, 11)):
    """Serial dependence: mean overlap with the draw `lag` back, per lag; returns
    sum of squared z-scores (expected mean K*K/N, hypergeometric variance)."""
    T, N = X.shape
    mu = K * K / N
    var = K * (K / N) * ((N - K) / N) * ((N - K) / (N - 1))
    z2 = 0.0
    out = {}
    for L in lags:
        ov = (X[L:] * X[:-L]).sum(1)
        z = (ov.mean() - mu) / math.sqrt(var / len(ov))
        out[L] = float(ov.mean())
        z2 += z * z
    return z2, out


def runs_z(seq):
    """Wald-Wolfowitz runs test z for a 0/1 sequence."""
    n1 = seq.sum(); n0 = len(seq) - n1
    if n1 == 0 or n0 == 0:
        return 0.0
    r = 1 + (seq[1:] != seq[:-1]).sum()
    n = n0 + n1
    mu = 2 * n0 * n1 / n + 1
    var = 2 * n0 * n1 * (2 * n0 * n1 - n) / (n * n * (n - 1))
    return float((r - mu) / math.sqrt(var)) if var > 0 else 0.0


def stat_runs(X):
    return float(sum(runs_z(X[:, i]) ** 2 for i in range(X.shape[1])))


def stat_triples(X):
    """Pearson X^2 on all C(N,3) triple counts (c=3), via the combinatorial number system."""
    T, N = X.shape
    S = np.sort(np.argsort(-X, axis=1, kind="stable")[:, :K], axis=1)
    a, b, c = [], [], []
    for i, j, l in combinations(range(K), 3):
        a.append(S[:, i]); b.append(S[:, j]); c.append(S[:, l])
    a, b, c = np.concatenate(a), np.concatenate(b), np.concatenate(c)
    comb2 = np.array([math.comb(x, 2) for x in range(N + 1)]); comb3 = np.array([math.comb(x, 3) for x in range(N + 1)])
    idx = a + comb2[b] + comb3[c]
    M = math.comb(N, 3)
    o = np.bincount(idx, minlength=M)
    e = T * math.comb(K, 3) / M
    return float(((o - e) ** 2 / e).sum())


def stat_maxnum(X):
    """Largest absolute standardized single-number deviation (exact family-wise test by MC)."""
    T, N = X.shape
    p = K / N
    z = (X.sum(0) - T * p) / math.sqrt(T * p * (1 - p))
    return float(np.abs(z).max())


def stat_drift(X, B=8):
    """Slowly varying per-number bias: X^2 of each number's counts across B consecutive blocks."""
    T, N = X.shape
    edges = np.linspace(0, T, B + 1).astype(int)
    C = np.array([X[a:b].sum(0) for a, b in zip(edges[:-1], edges[1:])], float)  # B x N
    sizes = np.diff(edges)[:, None].astype(float)
    rate = C.sum(0) / T
    E = sizes * rate[None, :]
    E = np.where(E > 0, E, 1e-9)
    return float(((C - E) ** 2 / E).sum())


def stat_sum(X):
    """Two-sided deviation of mean draw sum from its exact expectation."""
    T, N = X.shape
    s = (X * np.arange(1, N + 1)).sum(1)
    mu = K * (N + 1) / 2
    var = K * (N - K) * (N + 1) / 12
    return float(((s.mean() - mu) / math.sqrt(var / T)) ** 2)


def orderstat_moments(N, rng, S=200000):
    Y = np.sort(np.argsort(rng.random((S, N)), axis=1)[:, :K] + 1, axis=1).astype(float)
    return Y.mean(0), np.cov(Y.T)


def stat_Q(X, mu, Vinv):
    """Coronel-Brizio et al. (2008) order-statistic test Q = m (ybar-mu)' V^-1 (ybar-mu)."""
    Y = order_stats(X).astype(float)
    d = Y.mean(0) - mu
    return float(len(Y) * d @ Vinv @ d)


def holm(pvals):
    p = np.asarray(pvals, float)
    order = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    run = 0.0
    for r, i in enumerate(order):
        run = max(run, (m - r) * p[i])
        adj[i] = min(1.0, run)
    return adj


def bh(pvals):
    p = np.asarray(pvals, float)
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m)
    prev = 1.0
    for r in range(m - 1, -1, -1):
        i = order[r]
        prev = min(prev, p[i] * m / (r + 1))
        adj[i] = prev
    return adj


def audit(X, N, rng, S=5000):
    mu, V = orderstat_moments(N, rng)
    Vinv = np.linalg.inv(V)
    names = ["singles_X2", "pairs_X2", "triples_X2", "orderstat_Q", "overlap_lag1to10", "runs_per_number", "sum_mean", "max_number_dev", "drift_blocks"]
    fns = [stat_singles, stat_pairs, stat_triples, lambda Z: stat_Q(Z, mu, Vinv),
           lambda Z: stat_overlap(Z)[0], stat_runs, stat_sum, stat_maxnum, stat_drift]
    obs = [f(X) for f in fns]
    T = X.shape[0]
    null = np.zeros((S, len(fns)))
    for s in range(S):
        Z = sim_history(rng, T, N)
        null[s] = [f(Z) for f in fns]
    p = [(1 + (null[:, j] >= obs[j]).sum()) / (S + 1) for j in range(len(fns))]
    # per-number frequency tests (exact binomial-ish via hypergeometric margin: count ~ Bin(T, K/N))
    c = X.sum(0)
    pn = [float(stats.binomtest(int(ci), T, K / N).pvalue) for ci in c]
    pn_bh = bh(pn)
    _, ov = stat_overlap(X)
    return {
        "T": T, "N": N,
        "tests": {n: {"stat": round(o, 3), "p_mc": round(pp, 4)} for n, o, pp in zip(names, obs, p)},
        "holm_adjusted": dict(zip(names, [round(x, 4) for x in holm(p)])),
        "singles_GLS_asymptotic_p": float(stats.chi2.sf((N - 1) * obs[0] / (N - K), N - 1)),
        "per_number_min_p": float(min(pn)), "per_number_min_p_BH": float(pn_bh.min()),
        "per_number_counts": {i + 1: int(ci) for i, ci in enumerate(c)},
        "expected_count": T * K / N,
        "mean_overlap_by_lag": ov, "expected_overlap": K * K / N,
    }


# ----------------------------------------------------------------------------- prediction models
# Each model maps history H (T x N 0/1 matrix, chronological) -> score (higher = pick) and
# inclusion probabilities p (sum to K) used for the proper log score.

def _norm_p(w, N):
    w = np.clip(np.asarray(w, float), 1e-9, None)
    p = K * w / w.sum()
    return np.clip(p, 1e-3, 1 - 1e-3)


def m_uniform(H, N, rng):
    return rng.random(N), np.full(N, K / N)


def m_hot(H, N, rng, W=20):
    c = H[-W:].sum(0).astype(float)
    return c + 1e-6 * rng.random(N), _norm_p(c + 1, N)


def m_cold(H, N, rng, W=20):
    c = H[-W:].sum(0).astype(float)
    return -c + 1e-6 * rng.random(N), _norm_p(1.0 / (c + 1), N)


def m_overdue(H, N, rng):
    T = H.shape[0]
    gap = np.array([T - (np.nonzero(H[:, i])[0].max() + 1) if H[:, i].any() else T for i in range(N)], float)
    return gap + 1e-6 * rng.random(N), _norm_p(gap + 1, N)


def eb_alpha(counts, n_trials):
    """Empirical-Bayes Dirichlet concentration (symmetric, total alpha) by maximising the
    Dirichlet-multinomial marginal likelihood over a grid. Large alpha => uniform."""
    N = len(counts)
    grid = np.exp(np.linspace(np.log(1.0), np.log(1e6), 400))
    from scipy.special import gammaln
    ll = [gammaln(a) - gammaln(a + n_trials) + (gammaln(counts + a / N) - gammaln(a / N)).sum() for a in grid]
    j = int(np.argmax(ll))
    return float(grid[j]), float(ll[j] - ll[-1])  # alpha_hat, log BF vs (near) uniform


def m_dirichlet(H, N, rng):
    c = H.sum(0).astype(float)
    a, _ = eb_alpha(c, c.sum())
    post = (c + a / N) / (c.sum() + a)
    return post + 1e-9 * rng.random(N), _norm_p(post, N)


def m_markov(H, N, rng):
    """Lag-1 co-occurrence: P(i in draw t+1 | j in draw t), smoothed; summed over last draw."""
    if H.shape[0] < 3:
        return m_uniform(H, N, rng)
    A = H[:-1].T.astype(float) @ H[1:].astype(float)  # A[j,i]
    occ = H[:-1].sum(0).astype(float)
    P = (A + K / N) / (occ[:, None] + 1)
    last = np.nonzero(H[-1])[0]
    s = P[last].mean(0)
    return s + 1e-9 * rng.random(N), _norm_p(s, N)


def features(H, N):
    """Per-number features computed from history H, for predicting the next draw."""
    T = H.shape[0]
    f = []
    for W in (5, 10, 20, 50):
        w = min(W, T)
        f.append(H[-w:].mean(0) / (K / N) if w > 0 else np.ones(N))
    gap = np.array([T - (np.nonzero(H[:, i])[0].max() + 1) if H[:, i].any() else T for i in range(N)], float)
    f.append(np.log1p(gap))
    f.append(H[-1].astype(float) if T else np.zeros(N))
    f.append(np.arange(1, N + 1) / N)
    return np.column_stack(f)


def fit_logit(Xf, y, lam=1.0, iters=25):
    Xb = np.column_stack([np.ones(len(Xf)), Xf])
    w = np.zeros(Xb.shape[1])
    w[0] = math.log((y.mean() + 1e-6) / (1 - y.mean() + 1e-6))
    R = lam * np.eye(len(w)); R[0, 0] = 0
    for _ in range(iters):
        p = 1 / (1 + np.exp(-Xb @ w))
        g = Xb.T @ (p - y) + R @ w
        Hs = Xb.T @ (Xb * (p * (1 - p))[:, None]) + R
        w -= np.linalg.solve(Hs, g)
    return w


def m_logit(H, N, rng, burn=10, window=200):
    H = H[-window:]
    T = H.shape[0]
    if T <= burn + 2:
        return m_uniform(H, N, rng)
    Xs, ys = [], []
    for t in range(burn, T):
        Xs.append(features(H[:t], N)); ys.append(H[t])
    Xf = np.vstack(Xs); y = np.concatenate(ys).astype(float)
    mu, sd = Xf.mean(0), Xf.std(0) + 1e-9
    w = fit_logit((Xf - mu) / sd, y)
    xn = (features(H, N) - mu) / sd
    pr = 1 / (1 + np.exp(-(w[0] + xn @ w[1:])))
    return pr + 1e-9 * rng.random(N), _norm_p(pr, N)


LAMBDAS = (0.90, 0.95, 0.98, 0.99, 0.995, 1.0)


def m_drift(H, N, rng, horizon=60):
    """Discounted Beta-Binomial per number (prior worth one draw); discount chosen from LAMBDAS
    by the summed one-step predictive log-likelihood over the last `horizon` training draws."""
    T = H.shape[0]
    if T < 10:
        return m_uniform(H, N, rng)
    a0, b0 = K / N, 1 - K / N
    best, best_ll, best_post = 1.0, -np.inf, None
    Hf = H.astype(float)
    for lam in LAMBDAS:
        S = np.zeros(N); W = 0.0; ll = 0.0
        for t in range(T):
            if t >= max(5, T - horizon):
                p = _norm_p((a0 + S) / (a0 + b0 + W), N)
                y = H[t].astype(bool)
                ll += np.log(np.where(y, p, 1 - p)).sum()
            S = lam * S + Hf[t]; W = lam * W + 1.0
        if ll > best_ll:
            best, best_ll, best_post = lam, ll, (a0 + S) / (a0 + b0 + W)
    return best_post + 1e-9 * rng.random(N), _norm_p(best_post, N)


def m_antipop(H, N, rng, S=20000):
    cands = np.sort(np.argsort(rng.random((S, N)), axis=1)[:, :K] + 1, axis=1)
    sc = np.array([popularity(c) for c in cands])
    pick = cands[int(np.argmin(sc + 1e-6 * rng.random(S)))]
    score = np.zeros(N); score[pick - 1] = 1.0
    return score + 1e-9 * rng.random(N), np.full(N, K / N)


MODELS = {
    "uniform": m_uniform, "hot20": m_hot, "cold20": m_cold, "overdue": m_overdue,
    "dirichlet_eb": m_dirichlet, "markov_lag1": m_markov, "logit_features": m_logit,
    "drift_bayes": m_drift, "antipop_ev": m_antipop,
}


def hyper_pmf(N):
    return np.array([math.comb(K, m) * math.comb(N - K, K - m) / math.comb(N, K) for m in range(K + 1)])


def backtest(X, N, start, rng):
    res = {}
    pmf = hyper_pmf(N)
    mu0 = float((np.arange(K + 1) * pmf).sum())
    T = X.shape[0]
    for name, fn in MODELS.items():
        r = np.random.default_rng(SEED + zlib.crc32(name.encode()) % 1000)  # stable across processes
        matches, dls = [], []
        for t in range(start, T):
            H = X[:t]
            score, p = fn(H, N, r)
            pick = np.argsort(-score)[:K]
            y = X[t].astype(bool)
            matches.append(int(y[pick].sum()))
            ll = np.log(np.where(y, p, 1 - p)).sum()
            ll0 = np.log(np.where(y, K / N, 1 - K / N)).sum()
            dls.append(ll - ll0)
        res[name] = {"n": len(matches), "matches": matches, "dlogscore": dls}
    return res, pmf, mu0


def sum_pvalue(total, n, pmf):
    """Exact one-sided P(S >= total) where S is a sum of n iid hypergeometric match counts."""
    dist = np.array([1.0])
    for _ in range(n):
        dist = np.convolve(dist, pmf)
    return float(dist[total:].sum())


# ----------------------------------------------------------------------------- payout-aware picks
def popularity(c):
    """Heuristic popularity of a 7-set, built only from patterns that Wang et al. (2016)
    report as over-selected: birthday-range numbers (<=31, more so <=12), the number 7,
    consecutive runs, arithmetic progressions, and a single-decade cluster.
    Lower = rarer among human-chosen tickets (smaller expected jackpot split)."""
    c = sorted(c)
    s = sum(1.0 for x in c if x <= 31) + sum(0.5 for x in c if x <= 12)
    s += 1.0 if 7 in c else 0.0
    s += sum(1.0 for a, b in zip(c, c[1:]) if b - a == 1)
    for a, b, d in combinations(c, 3):
        if b - a == d - b:
            s += 0.5
    if len({x // 10 for x in c}) <= 2:
        s += 1.0
    return s


def pick_sets(N, rng, n_sets=2, S=300000, max_overlap=1):
    cands = np.sort(np.argsort(rng.random((S, N)), axis=1)[:, :K] + 1, axis=1)
    sc = np.array([popularity(c) for c in cands])
    order = np.lexsort((rng.random(S), sc))
    chosen = []
    for i in order:
        c = set(cands[i].tolist())
        if all(len(c & set(o)) <= max_overlap for o in chosen):
            chosen.append(sorted(c))
        if len(chosen) == n_sets:
            break
    return [(c, popularity(c)) for c in chosen]


# ----------------------------------------------------------------------------- main
def main(path, out):
    rng = np.random.default_rng(SEED)
    e50, e52 = load(path)
    X50, X52 = to_matrix(e50, 50), to_matrix(e52, 52)
    report = {"data": {"E50": [str(e50[0][0]), str(e50[-1][0]), len(e50)],
                       "E52": [str(e52[0][0]), str(e52[-1][0]), len(e52)]}}

    # 1. randomness audit
    report["audit"] = {"E50": audit(X50, 50, rng), "E52": audit(X52, 52, rng)}
    # bonus ball: uniform over the N-7 numbers not drawn -> marginally uniform over N
    for era, draws, N in (("E50", e50, 50), ("E52", e52, 52)):
        b = np.bincount([d[2] - 1 for d in draws], minlength=N)
        e = len(draws) / N
        x2 = float(((b - e) ** 2 / e).sum())
        report["audit"][era]["bonus_X2"] = round(x2, 2)
        report["audit"][era]["bonus_p_asym"] = round(float(stats.chi2.sf(x2, N - 1)), 4)

    # 2. backtest (rolling origin, fixed hyperparameters chosen before looking at results)
    bt = {}
    for era, X, N, start in (("E50", X50, 50, BURN50), ("E52", X52, 52, 20)):
        bt[era] = backtest(X, N, start, rng)
    summary = {}
    for name in MODELS:
        tot, n, mu, pv_parts, dls = 0, 0, 0.0, [], []
        dist = np.array([1.0])
        for era in ("E50", "E52"):
            r, pmf, mu0 = bt[era]
            tot += sum(r[name]["matches"]); n += r[name]["n"]; mu += r[name]["n"] * mu0
            for _ in range(r[name]["n"]):
                dist = np.convolve(dist, pmf)
            dls += r[name]["dlogscore"]
        p_match = float(dist[tot:].sum())
        dls = np.array(dls)
        t_ls = float(dls.mean() / (dls.std(ddof=1) / math.sqrt(len(dls)))) if dls.std() > 0 else 0.0
        p_ls = float(stats.t.sf(t_ls, len(dls) - 1)) if dls.std() > 0 else 0.5
        summary[name] = {"n_test_draws": n, "total_matches": tot, "expected": round(mu, 2),
                         "mean_matches": round(tot / n, 4), "expected_mean": round(mu / n, 4),
                         "p_exact_one_sided": round(p_match, 4),
                         "mean_dlogscore_vs_uniform": round(float(dls.mean()), 4),
                         "p_logscore_one_sided": round(p_ls, 4)}
    names = [m for m in MODELS if m != "uniform"]
    hm = holm([summary[m]["p_exact_one_sided"] for m in names])
    hl = holm([summary[m]["p_logscore_one_sided"] for m in names])
    for m, a, b in zip(names, hm, hl):
        summary[m]["holm_p_matches"] = round(float(a), 4)
        summary[m]["holm_p_logscore"] = round(float(b), 4)
    report["backtest"] = summary
    # power: smallest mean-match lift detectable at alpha=0.05/6 (Holm worst case), power 0.8
    n_tot = summary["uniform"]["n_test_draws"]
    sd = math.sqrt(K * (K / 51) * (44 / 51) * (44 / 50))
    report["power_min_detectable_lift_matches"] = round((stats.norm.isf(0.05 / (len(MODELS) - 1)) + stats.norm.isf(0.2)) * sd / math.sqrt(n_tot), 3)

    # 3. EB Dirichlet on the current era: evidence for any number bias?
    c52 = X52.sum(0).astype(float)
    a_hat, logbf = eb_alpha(c52, c52.sum())
    report["dirichlet_E52"] = {"alpha_hat": round(a_hat, 1), "log_BF_vs_uniform": round(logbf, 3)}

    # 4. next-draw picks (payout-aware; uniform odds by construction)
    sets = pick_sets(52, np.random.default_rng(SEED + 1))
    report["picks_next_draw"] = [{"numbers": c, "popularity_score": round(s, 2)} for c, s in sets]
    pmf52 = hyper_pmf(52)
    report["match_pmf_one_line_E52"] = [float(x) for x in pmf52]
    report["jackpot_odds_one_line"] = math.comb(52, 7)

    json.dump(report, open(f"{out}/results.json", "w"), indent=1, default=int)
    # compact printout
    s = {k: v for k, v in report.items() if k not in ("audit",)}
    print(json.dumps(s, indent=1, default=int))
    for era in ("E50", "E52"):
        a = report["audit"][era]
        print(era, json.dumps({k: a[k] for k in ("T", "tests", "holm_adjusted", "singles_GLS_asymptotic_p",
              "per_number_min_p", "per_number_min_p_BH", "mean_overlap_by_lag", "expected_overlap",
              "bonus_X2", "bonus_p_asym")}, indent=0))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
