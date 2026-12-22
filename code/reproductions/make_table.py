"""Build the reproduction table (LaTeX and Markdown) from results/reproductions/*.json."""
import json, os, sys
root = sys.argv[1] if len(sys.argv) > 1 else "."
R = os.path.join(root, "results", "reproductions")
def j(name):
    p = os.path.join(R, name)
    return json.load(open(p)) if os.path.exists(p) else None
def fp(p):
    if p is None: return "--"
    if p == 0: return "$<10^{-300}$"
    if p < 1e-3:
        import math; e = math.floor(math.log10(p)); return "$%.0f\\times10^{%d}$" % (p / 10 ** e, e)
    return "%.3f" % p
rows = []
def md_p(t):
    return t.replace("$", "").replace("\\times", "×").replace("^{", "^").replace("}", "")
for f, label, data in (("bilstm_israel_synthetic.json", "BiLSTM (2022)", "6/37, 4,047 synth."),
                       ("bilstm_megamillions_synthetic.json", "BiLSTM (2023)", "5/70, 1,896 synth."),
                       ("bilstm_lottomax_real.json", "BiLSTM, same code", "Lotto Max, 722 real")):
    r = j(f)
    if r is None: continue
    o, c = r["original_last20pct_in_sample"], r["clean_test"]
    rows.append(dict(model=label, data=data, epochs=r["epochs"],
        orig="%.2f vs %.2f" % (o["hits"] / o["n"], o["expected"] / o["n"]), orig_p=fp(o["p"]),
        clean="%.2f vs %.2f" % (c["hits"] / c["n"], c["expected"] / c["n"]), clean_p=fp(c["p"]),
        acc="%.0f\\%% / %.0f\\%%" % (100 * r["original_keras_accuracy_all"], 100 * r["clean_test_keras_accuracy"]),
        loss="%.3f" % r["original_final_loss"]))
k = j("keras_dlt_synthetic.json")
if k:
    i, o = k["in_sample"], k["rolling"]; e = k["expected_per_draw"]
    rows.append(dict(model="Keras (2022)", data="Super Lotto, synth.", epochs=200, orig="%.2f vs %.2f" % (i["mean"], e), orig_p=fp(i["p"]),
        clean="%.2f vs %.2f" % (o["mean"], e), clean_p=fp(o["p"]), acc="--", loss="--"))
c = j("cdm_pick3_synthetic.json")
tex = ["\\begin{tabular}{llrrrr}", "\\toprule",
       "Model & Data & Original & $p$ & Clean & $p$\\\\", "\\midrule"]
for r in rows:
    tex.append("%s & %s & %s & %s & %s & %s\\\\" % (r["model"], r["data"], r["orig"], r["orig_p"], r["clean"], r["clean_p"]))
if c:
    i, o = c["in_sample_21"], c["out_of_sample_21"]
    tex.append("CDM (2024) & Pick 3, 5,844 synth. & %d vs %.1f & %s & %d vs %.1f & %s\\\\" %
               (i["hits"], i["expected"], fp(i["p_one_sided"]), o["hits"], o["expected"], fp(o["p_one_sided"])))
tex += ["\\bottomrule", "\\end{tabular}"]
open(os.path.join(R, "table.tex"), "w").write("\n".join(tex) + "\n")
md = ["| Model | Data | Epochs | Original protocol (matches/draw vs chance) | p | Clean protocol | p | Keras 'accuracy' in-sample / held-out | final training loss |",
      "|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    md.append("| %s | %s | %d | %s | %s | %s | %s | %s | %s |" % (r["model"], r["data"], r["epochs"], r["orig"], md_p(r["orig_p"]),
              r["clean"], md_p(r["clean_p"]), r["acc"].replace("\\", ""), r["loss"]))
open(os.path.join(R, "table.md"), "w").write("\n".join(md) + "\n")
print("\n".join(tex)); print("\n".join(md))
