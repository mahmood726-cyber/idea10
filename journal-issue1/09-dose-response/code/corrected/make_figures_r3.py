"""Round 3 figures: figure_r3_coverage.png (main Fig 1) and figure_r3_real.png (main Fig 2). Run after aggregate_r3.py."""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[2]; F = ROOT / "figures"
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
s = pd.read_csv(ROOT / "results" / "r3_summary.csv"); s["scenario"] = s.scenario.astype(str)
SC = [("1_linear", "1 Linear"), ("3_log", "3 Logarithmic"), ("4_threshold", "4 Threshold"), ("6_jshape", "6 Kinked increasing")]
lines = [("A5", 3, "two_reml", "3 knots, two-stage", "#999999", "-"), ("A5", 5, "two_reml", "5 knots, two-stage", "#0b5394", "-"),
         ("A5", 3, "one_reml", "3 knots, one-stage", "#999999", "--"), ("A5", 5, "one_reml", "5 knots, one-stage", "#0b5394", "--")]
fig, ax = plt.subplots(1, 4, figsize=(7.2, 2.4), sharey=True)
for a, (sc, lab) in zip(ax, SC):
    for des, nk, me, name, col, ls in lines:
        q = s[(s.design == des) & (s.scenario == sc) & (s.knots == nk) & (s.method == me)].sort_values("k")
        q = q[q.coverage.notna() & (q.n_ok >= 10) & q.k.isin([5, 15, 30])]
        if len(q):
            a.errorbar(q.k, 100 * q.coverage, yerr=196 * q.coverage_mcse.fillna(0), color=col, ls=ls, marker="o", ms=3, lw=1, label=name)
    a.axhline(95, color="black", lw=.6, ls=":"); a.set_title(lab, fontsize=8, loc="left"); a.set_xlabel("Number of studies (k)")
    a.set_xticks([5, 15, 30])
ax[0].set_ylabel("Coverage of 95% CI (%)"); ax[0].set_ylim(30, 100); fig.legend(*ax[0].get_legend_handles_labels(), frameon=False, fontsize=6.5, loc="lower center", ncol=3)
fig.tight_layout(rect=(0, .08, 1, 1)); fig.savefig(F / "figure_r3_coverage.png", dpi=300); plt.close(fig)

d = pd.read_csv(ROOT / "results" / "real_curves.csv")
sty = {"two_fixed": ("Fixed effect", "#cc0000"), "two_reml": ("REML, two-stage", "#0b5394"), "one_reml": ("REML, one-stage", "#38761d"),
       "two_reml_jr_floor": ("REML + Jackson-Riley (floored)", "#e69138")}
fig, ax = plt.subplots(1, 2, figsize=(7.2, 3.0))
for a, (ds, title, xl) in zip(ax, [("alcohol_crc", "Alcohol and colorectal cancer (8 studies)", "Alcohol (g/day)"),
                                    ("coffee_mort", "Coffee and all-cause mortality", "Coffee (cups/day)")]):
    for me, (lab, col) in sty.items():
        g = d[(d.dataset == ds) & (d.knots == 3) & (d.method == me)]
        a.plot(g.dose, np.exp(g.logrr), color=col, lw=1.2, label=lab)
        a.plot(g.dose, np.exp(g.lo), color=col, lw=.7, ls="--"); a.plot(g.dose, np.exp(g.hi), color=col, lw=.7, ls="--")
    a.axhline(1, color="black", lw=.5); a.set_title(title, fontsize=8, loc="left"); a.set_xlabel(xl); a.set_ylabel("Relative risk vs dose 0")
ax[0].legend(frameon=False, fontsize=6.5, loc="upper left")
fig.tight_layout(); fig.savefig(F / "figure_r3_real.png", dpi=300); plt.close(fig)
print("figures written")
