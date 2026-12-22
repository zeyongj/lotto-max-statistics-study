"""Figures for the paper. Usage: python3 -I make_figures.py <repo_root>
fig_power.pdf : power of the single-number test against the weight of one number
fig_repro.pdf : reproduced prediction claims, matches per draw relative to chance,
                scored on training draws vs on unseen draws"""
import sys, os, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
root = sys.argv[1]; R = os.path.join(root, "results")
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE = "#257de0", "#f47230"
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})

# --- power curves
pc = json.load(open(os.path.join(R, "v2", "power_curve.json")))
fig, ax = plt.subplots(figsize=(5.2, 3.0))
for key, col, lab in (("E50", BLUE, "7 of 50, 722 draws"), ("E52", ORANGE, "7 of 52, 72 draws")):
    xs, ys = zip(*pc[key]["curve"])
    ax.plot(xs, ys, color=col, lw=2, marker="o", ms=4, mec="white", mew=1)
    if key == "E50":
        ax.annotate(lab, (2.0, 1.0), xytext=(0, -14), textcoords="offset points", color=INK, fontsize=8, ha="left")
    else:
        ax.annotate(lab, (2.5, pc[key]["curve"][-2][1]), xytext=(6, -12), textcoords="offset points", color=INK, fontsize=8, ha="left")
ax.axhline(0.05, color=INK2, lw=0.8, ls=":")
ax.text(3.0, 0.07, "size 0.05", color=INK2, fontsize=7, ha="right")
ax.set_xlabel("Relative weight of one number ($w$)"); ax.set_ylabel("Power at the 5% level")
ax.set_ylim(0, 1.05); ax.set_xlim(0.95, 3.05); ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(os.path.join(root, "paper", "fig_power.pdf")); plt.close(fig)

# --- reproductions: ratio of mean matches to chance, original vs clean protocol
rows = []
def add(label, f, orig_key, clean_key):
    p = os.path.join(R, "reproductions", f)
    if not os.path.exists(p): return
    r = json.load(open(p)); o, c = r[orig_key], r[clean_key]
    eo = o["expected"] / o["n"] if "expected" in o else r["expected_per_draw"]
    ec = c["expected"] / c["n"] if "expected" in c else r["expected_per_draw"]
    mo = o["hits"] / o["n"] if "hits" in o else o["mean"]
    mc = c["hits"] / c["n"] if "hits" in c else c["mean"]
    rows.append((label, mo / eo, mc / ec))
add("BiLSTM (2022)\nIsraeli Lotto, synthetic", "bilstm_israel_synthetic.json", "original_last20pct_in_sample", "clean_test")
add("BiLSTM (2023)\nMega Millions, synthetic", "bilstm_megamillions_synthetic.json", "original_last20pct_in_sample", "clean_test")
add("Same BiLSTM\nLotto Max, real", "bilstm_lottomax_real.json", "original_last20pct_in_sample", "clean_test")
add("Keras (2022)\nSuper Lotto, synthetic", "keras_dlt_synthetic.json", "in_sample", "rolling")
fig, ax = plt.subplots(figsize=(5.2, 0.62 * len(rows) + 1.0))
ax.set_ylim(-0.7, len(rows) - 0.25)
h = 0.36
for i, (lab, a, b) in enumerate(rows):
    y = len(rows) - 1 - i
    ax.barh(y + h / 2 + 0.01, a, height=h, color=ORANGE, edgecolor="white", lw=1)
    ax.barh(y - h / 2 - 0.01, b, height=h, color=BLUE, edgecolor="white", lw=1)
    ax.text(a + 0.05, y + h / 2, f"{a:.1f}x", va="center", fontsize=8, color=INK)
    ax.text(max(b, 1) + 0.08, y - h / 2, f"{b:.2f}x", va="center", fontsize=8, color=INK)
ax.axvline(1, color=INK, lw=1)
ax.text(1.06, len(rows) - 0.42, "chance", fontsize=7, color=INK2, ha="left")
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=8)
ax.set_xlabel("Mean matched numbers per draw, relative to chance")
ax.set_xlim(0, max(r[1] for r in rows) * 1.18); ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=ORANGE, label="Scored on draws used for training (original protocol)"),
                   Patch(color=BLUE, label="Scored on later, unseen draws (clean protocol)")],
          loc="upper center", bbox_to_anchor=(0.42, -0.22), ncol=1, frameon=False, prop={"family": "serif", "size": 7.5})
fig.tight_layout(); fig.savefig(os.path.join(root, "paper", "fig_repro.pdf")); plt.close(fig)
print("figures written:", len(rows), "reproduction rows")
