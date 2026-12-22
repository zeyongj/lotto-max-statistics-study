"""Reproduction of the stacked bidirectional-LSTM lottery predictor described in
Polanitzer (2022, Israeli Lotto 6/37) and Polanitzer (2023, Mega Millions 5/70 + 1/25).

Architecture and training settings follow the articles: 4 x Bidirectional(LSTM(240)),
Dropout(0.2) after the first two, Dense(hidden), Dense(k); Adam(lr=1e-4), MSE loss,
metrics=['accuracy'], batch 100, window of 7 previous draws, StandardScaler.
Unreported details (Dense hidden width for 2022, dropout rate for 2022) are set to the
values given in the 2023 article (Dense(70), Dropout(0.2)).

Two protocols on the same data:
  original : scaler and model fit on ALL windows; the evaluated draws are training labels.
  clean    : time-ordered split; scaler and model fit on the first 80% only; one-step-ahead
             predictions for the last 20% use only earlier draws as input.
Score: number of distinct predicted main numbers (rounded, clipped) that are in the drawn set,
compared with the exact hypergeometric null for a random pick of the same size.

Usage: python3 -I bilstm_repro.py <game> <data> <epochs> <seed> <out.json>
  game in {israel, megamillions, lottomax}; data = 'synthetic' or a CSV path
"""
import sys, json, os, time
import numpy as np
from scipy.stats import hypergeom

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

GAMES = {  # main numbers k of N, optional extra ball (k2 of N2), draws in the article
    "israel":       dict(k=6, N=37, extra=None, n_draws=4047),
    "megamillions": dict(k=5, N=70, extra=25,   n_draws=1896),
    "lottomax":     dict(k=7, N=50, extra=None, n_draws=722),
}

def synthetic(game, seed):
    g = GAMES[game]; rng = np.random.default_rng(seed)
    rows = []
    for _ in range(g["n_draws"]):
        r = sorted(rng.choice(np.arange(1, g["N"] + 1), g["k"], replace=False))
        if g["extra"]:
            r = r + [int(rng.integers(1, g["extra"] + 1))]
        rows.append(r)
    return np.array(rows, dtype=float)

def load_csv(path, game):
    g = GAMES[game]; rows = []
    with open(path) as f:
        next(f)
        for line in f:
            p = line.strip().split(",")
            if game == "lottomax" and p[0] >= "2026-04-14":
                continue  # 7-of-50 era only
            rows.append(sorted(int(x) for x in p[1:1 + g["k"]]))
    return np.array(rows, dtype=float)

def windows(a, w=7):
    X = np.array([a[i:i + w] for i in range(len(a) - w)])
    y = np.array([a[i + w] for i in range(len(a) - w)])
    return X, y

def build(k_out, n_feat, seed):
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers
    keras.utils.set_random_seed(seed)
    m = keras.Sequential([
        keras.Input(shape=(7, n_feat)),
        layers.Bidirectional(layers.LSTM(240, return_sequences=True)),
        layers.Dropout(0.2),
        layers.Bidirectional(layers.LSTM(240, return_sequences=True)),
        layers.Dropout(0.2),
        layers.Bidirectional(layers.LSTM(240, return_sequences=True)),
        layers.Bidirectional(layers.LSTM(240, return_sequences=False)),
        layers.Dense(70),
        layers.Dense(k_out),
    ])
    m.compile(optimizer=keras.optimizers.Adam(learning_rate=1e-4), loss="mse", metrics=["accuracy"])
    return m

def score(pred_unscaled, truth, k, N):
    """distinct rounded main-number predictions in range vs drawn main numbers"""
    hits, sizes = [], []
    for p, t in zip(pred_unscaled, truth):
        s = set(int(v) for v in np.clip(np.rint(p[:k]), 1, N))
        hits.append(len(s & set(int(v) for v in t[:k]))); sizes.append(len(s))
    return np.array(hits), np.array(sizes)

def null_p(hits, sizes, k, N):
    """exact one-sided p for total hits: convolution of hypergeometric pmfs"""
    dist = np.array([1.0])
    for m in sizes:
        pmf = hypergeom(N, k, m).pmf(np.arange(0, m + 1))
        dist = np.convolve(dist, pmf)
    tot = int(hits.sum()); exp = float(sum(m * k / N for m in sizes))
    return float(dist[tot:].sum()), exp

def keras_accuracy(model, X, y):
    """what metrics=['accuracy'] reports for an MSE model with vector output:
    categorical accuracy = argmax(y_true) == argmax(y_pred)"""
    p = model.predict(X, verbose=0)
    return float(np.mean(np.argmax(p, 1) == np.argmax(y, 1)))

def run(game, data, epochs, seed):
    from sklearn.preprocessing import StandardScaler
    g = GAMES[game]
    a = synthetic(game, seed) if data == "synthetic" else load_csv(data, game)
    k, N = g["k"], g["N"]; out = dict(game=game, data=data, epochs=epochs, seed=seed, draws=len(a))
    # ---- original protocol
    sc = StandardScaler().fit(a); X, y = windows(sc.transform(a))
    t0 = time.time(); m = build(a.shape[1], a.shape[1], seed)
    h = m.fit(X, y, batch_size=100, epochs=epochs, verbose=0)
    out["original_train_seconds"] = round(time.time() - t0)
    out["original_final_loss"] = float(h.history["loss"][-1])
    out["original_final_keras_accuracy"] = float(h.history["accuracy"][-1])
    tail = 9 if game == "megamillions" else 1   # the articles show 9 and 1 "test" draws
    for name, idx in (("original_last_shown", slice(len(X) - tail, len(X))),
                      ("original_last20pct_in_sample", slice(int(0.8 * len(X)), len(X)))):
        pu = sc.inverse_transform(m.predict(X[idx], verbose=0)); tu = sc.inverse_transform(y[idx])
        hits, sizes = score(pu, tu, k, N); p, e = null_p(hits, sizes, k, N)
        out[name] = dict(n=int(len(hits)), hits=int(hits.sum()), expected=round(e, 2), p=p,
                         mean_hits=float(hits.mean()))
    out["original_keras_accuracy_all"] = keras_accuracy(m, X, y)
    # ---- clean protocol
    cut = int(0.8 * len(a))
    sc2 = StandardScaler().fit(a[:cut]); A = sc2.transform(a)
    Xtr, ytr = windows(A[:cut]); Xall, yall = windows(A)
    test = slice(cut - 7, len(Xall))   # windows whose target index >= cut
    m2 = build(a.shape[1], a.shape[1], seed)
    m2.fit(Xtr, ytr, batch_size=100, epochs=epochs, verbose=0)
    pu = sc2.inverse_transform(m2.predict(Xall[test], verbose=0)); tu = sc2.inverse_transform(yall[test])
    hits, sizes = score(pu, tu, k, N); p, e = null_p(hits, sizes, k, N)
    out["clean_test"] = dict(n=int(len(hits)), hits=int(hits.sum()), expected=round(e, 2), p=p,
                             mean_hits=float(hits.mean()), mean_distinct=float(sizes.mean()))
    out["clean_test_keras_accuracy"] = keras_accuracy(m2, Xall[test], yall[test])
    # trivial reference for the 'accuracy' metric: always put the argmax on the column that is
    # usually largest (last main number)
    yt = yall[test]; out["trivial_accuracy_last_main_is_max"] = float(np.mean(np.argmax(yt, 1) == k - 1))
    # random baseline: uniform random pick of k distinct numbers
    rng = np.random.default_rng(seed + 1)
    rnd = np.array([sorted(rng.choice(np.arange(1, N + 1), k, replace=False)) for _ in range(len(tu))], float)
    hits, sizes = score(rnd, tu, k, N); p, e = null_p(hits, sizes, k, N)
    out["random_baseline_test"] = dict(n=int(len(hits)), hits=int(hits.sum()), expected=round(e, 2), p=p)
    return out

if __name__ == "__main__":
    game, data, epochs, seed, path = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    res = run(game, data, epochs, seed)
    json.dump(res, open(path, "w"), indent=1); print(json.dumps(res, indent=1))
