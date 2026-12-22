"""Closest-possible reproduction of Gao (2022), 'Keras神经网络预测大乐透彩票的实现',
Microcomputer Applications 38(3):189-192, on synthetic fair Super Lotto (大乐透) draws.

The abstract gives: a multi-input, multi-output Keras model; input = time series of the 7
numbers; output = for each of the 7 positions, the probability of each ball; trained on the
most recent 100 draws; compared with a baseline. Layer sizes, window, epochs and the test
design are not in the abstract and the full text was not reachable from our environment, so
we choose: window 10, one LSTM(64) shared trunk, 7 softmax heads (35 classes for the 5 front
positions, 12 for the 2 back positions), Adam, 200 epochs, batch 16.

Protocols
  in-sample : fit on the latest 100 draws, score the model's picks on those same 100 draws
  rolling   : for each of the last T target draws, fit on the 100 draws before it, predict it
Score: front matches (of 5) + back matches (of 2), against the exact hypergeometric null and a
seeded random pick. Usage: python3 -I dlt_repro.py <targets> <seed> <out.json>
"""
import sys, json, os
import numpy as np
from scipy.stats import hypergeom
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
W, HIST, EPOCHS = 10, 100, 200

def synth(n, rng):
    f = np.sort(np.array([rng.choice(35, 5, replace=False) + 1 for _ in range(n)]), 1)
    b = np.sort(np.array([rng.choice(12, 2, replace=False) + 1 for _ in range(n)]), 1)
    return np.hstack([f, b])

def build(seed):
    from tensorflow import keras
    from tensorflow.keras import layers
    keras.utils.set_random_seed(seed)
    inp = keras.Input(shape=(W, 7))
    h = layers.LSTM(64)(inp)
    outs = [layers.Dense(35 if i < 5 else 12, activation="softmax", name=f"p{i}")(h) for i in range(7)]
    m = keras.Model(inp, outs)
    m.compile(optimizer="adam", loss=["sparse_categorical_crossentropy"] * 7)
    return m

def windows(D):
    X = np.array([D[i:i + W] for i in range(len(D) - W)], float)
    X[:, :, :5] /= 35.0; X[:, :, 5:] /= 12.0
    Y = [D[W:, i] - 1 for i in range(7)]
    return X, Y

def picks(probs):
    """distinct front (5 of 35) and back (2 of 12) numbers: highest probability per position,
    skipping numbers already taken"""
    out = []
    for r in range(probs[0].shape[0]):
        f, b = [], []
        for i in range(5):
            for c in np.argsort(-probs[i][r]):
                if c + 1 not in f: f.append(c + 1); break
        for i in range(5, 7):
            for c in np.argsort(-probs[i][r]):
                if c + 1 not in b: b.append(c + 1); break
        out.append((f, b))
    return out

def score(pk, truth):
    return np.array([len(set(f) & set(t[:5])) + len(set(b) & set(t[5:])) for (f, b), t in zip(pk, truth)])

def pval(total, n):
    pf = hypergeom(35, 5, 5).pmf(np.arange(6)); pb = hypergeom(12, 2, 2).pmf(np.arange(3))
    one = np.convolve(pf, pb); dist = np.array([1.0])
    for _ in range(n): dist = np.convolve(dist, one)
    return float(dist[int(total):].sum())

EXP = 5 * 5 / 35 + 2 * 2 / 12

def main(T, seed, path):
    rng = np.random.default_rng(seed)
    D = synth(HIST + T + W, rng)
    out = {"targets": T, "seed": seed, "expected_per_draw": round(EXP, 4)}
    # in-sample: the latest 100 draws (plus window) as training, scored on themselves
    tr = D[-(HIST + W):]; X, Y = windows(tr); m = build(seed)
    m.fit(X, Y, epochs=EPOCHS, batch_size=16, verbose=0)
    s = score(picks(m.predict(X, verbose=0)), tr[W:])
    out["in_sample"] = {"n": int(len(s)), "mean": float(s.mean()), "p": pval(s.sum(), len(s))}
    # rolling: fit on the 100 draws before each target
    hits = []
    for t in range(len(D) - T, len(D)):
        hist = D[t - HIST - W:t]; X, Y = windows(hist); m = build(seed + t)
        m.fit(X, Y, epochs=EPOCHS, batch_size=16, verbose=0)
        x = np.array([D[t - W:t]], float); x[:, :, :5] /= 35.0; x[:, :, 5:] /= 12.0
        hits.append(int(score(picks(m.predict(x, verbose=0)), D[t:t + 1])[0]))
    hits = np.array(hits)
    out["rolling"] = {"n": int(len(hits)), "mean": float(hits.mean()), "p": pval(hits.sum(), len(hits))}
    rp = [(sorted(rng.choice(35, 5, replace=False) + 1), sorted(rng.choice(12, 2, replace=False) + 1)) for _ in range(T)]
    r = score(rp, D[-T:])
    out["random_baseline"] = {"n": int(len(r)), "mean": float(r.mean()), "p": pval(r.sum(), len(r))}
    json.dump(out, open(path, "w"), indent=1); print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
