"""Figures 1 and 2 from results/sim/*.csv and *.bydose."""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[2]
SIM, F = ROOT / "results" / "sim", ROOT / "figures"
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
agg = pd.concat([pd.read_csv(p) for p in SIM.glob("*.csv")])
by = pd.concat([pd.read_csv(p) for p in SIM.glob("*.bydose")])
SC = [("1_linear", "1 Linear"), ("2_quadratic", "2 Quadratic"), ("3_log", "3 Logarithmic"), ("4_threshold", "4 Threshold"),
      ("5_ushape", "5 U-shaped"), ("6_jshape", "6 Kinked increasing"), ("7_curved_het", "7 Quadratic, curved heterogeneity")]
def truth(name, x):
    x = np.asarray(x, float)
    f = {"1_linear": lambda v: .01 * v, "2_quadratic": lambda v: .01 * v - .0001 * v ** 2, "3_log": lambda v: .3 * np.log(v + 1),
         "4_threshold": lambda v: .01 * np.maximum(v - 50, 0), "5_ushape": lambda v: .0002 * (v - 50) ** 2,
         "6_jshape": lambda v: np.where(v < 20, -.01 * (20 - v), .0002 * (v - 20) ** 2),
         "7_curved_het": lambda v: .01 * v - .0001 * v ** 2}[name]
    return f(x) - f(np.zeros(1))
fig, ax = plt.subplots(2, 4, figsize=(7.2, 4.0))
for a, (key, lab) in zip(ax.flat, SC):
    x = np.linspace(0, 100, 301)
    a.plot(x, truth(key, x), color="black", lw=1.2, label="true curve")
    b = by[(by.scenario == key) & (by.k == 15) & (by.method == "two_reml")].sort_values("dose")
    a.plot(b.dose, truth(key, b.dose) + b.err, "o", ms=3, color="#0b5394", label="mean REML estimate")
    a.set_title(lab if len(lab) < 20 else "7 Quadratic, curved het.", fontsize=8, loc="left")
    a.set_xlabel("Dose")
ax.flat[-1].axis("off")
h, l = ax.flat[0].get_legend_handles_labels()
ax.flat[-1].legend(h, l, loc="center", frameon=False)
ax[0, 0].set_ylabel("Log relative risk vs dose 0"); ax[1, 0].set_ylabel("Log relative risk vs dose 0")
fig.tight_layout(); fig.savefig(F / "figure1_curves.png", dpi=300); plt.close(fig)

M = [("two_fixed", "Fixed effect", "#999999", "v"), ("two_mm", "Moments", "#b45f06", "s"), ("two_reml", "REML", "#0b5394", "o"),
     ("two_reml_jr", "REML + Jackson-Riley", "#38761d", "^"), ("two_reml_jr_floor", "REML + J-R, floored", "#741b47", "D")]
fig, ax = plt.subplots(2, 4, figsize=(7.2, 4.2), sharey=True)
for a, (key, lab) in zip(ax.flat, SC):
    for m, name, col, mk in M:
        d = agg[(agg.scenario == key) & (agg.method == m)].sort_values("k")
        a.plot(d.k, 100 * d.coverage, marker=mk, color=col, lw=1, ms=3.5, label=name)
    a.axhline(95, color="black", lw=0.7, ls="--")
    a.set_title(lab if len(lab) < 20 else "7 Quadratic, curved het.", fontsize=8, loc="left")
    a.set_xticks([5, 10, 15, 30]); a.set_ylim(0, 102); a.set_xlabel("Studies (k)")
ax.flat[-1].axis("off")
h, l = ax.flat[0].get_legend_handles_labels()
ax.flat[-1].legend(h, l, loc="center", frameon=False)
ax[0, 0].set_ylabel("Coverage (%)"); ax[1, 0].set_ylabel("Coverage (%)")
fig.tight_layout(); fig.savefig(F / "figure2_coverage.png", dpi=300); plt.close(fig)
fig, ax = plt.subplots(2, 4, figsize=(7.2, 4.2), sharey=True)
for a, (key, lab) in zip(ax.flat, SC):
    for k, col, mk in [(5, "#b45f06", "s"), (15, "#0b5394", "o"), (30, "#38761d", "^")]:
        d = by[(by.scenario == key) & (by.k == k) & (by.method == "two_reml")].sort_values("dose")
        a.plot(d.dose, 100 * d["cov"], marker=mk, color=col, lw=1, ms=3.5, label=f"k = {k}")
    a.axhline(95, color="black", lw=0.7, ls="--")
    a.set_title(lab if len(lab) < 20 else "7 Quadratic, curved het.", fontsize=8, loc="left")
    a.set_ylim(-2, 102); a.set_xlabel("Dose")
ax.flat[-1].axis("off")
h, l = ax.flat[0].get_legend_handles_labels()
ax.flat[-1].legend(h, l, loc="center", frameon=False)
ax[0, 0].set_ylabel("Coverage (%)"); ax[1, 0].set_ylabel("Coverage (%)")
fig.tight_layout(); fig.savefig(F / "figure3_coverage_by_dose.png", dpi=300); plt.close(fig)
print("ok", len(agg))

# Figures 4 and 5: knot number (REML; knots_summary.csv from score_knots.py)
ks = pd.read_csv(ROOT / "results" / "knots_summary.csv")
KN = [(3, "3 knots", "#0b5394", "o"), (4, "4 knots", "#b45f06", "s"), (5, "5 knots", "#38761d", "^")]
for design, fname in ((3, "figure4_knots_3doses.png"), (5, "figure5_knots_5doses.png")):
    fig, ax = plt.subplots(2, 4, figsize=(7.2, 4.2), sharey=True)
    for a, (key, lab) in zip(ax.flat, SC):
        for nk, name, col, mk in KN:
            d = ks[(ks.design == design) & (ks.scenario == key) & (ks.knots == nk) & (ks.method == "two_reml")].sort_values("k")
            if len(d):
                a.errorbar(d.k, 100 * d.coverage, yerr=196 * d.coverage_mcse, marker=mk, color=col, lw=1, ms=3.5, capsize=1.5, label=name)
        a.axhline(95, color="black", lw=0.7, ls="--")
        a.set_title(lab if len(lab) < 20 else "7 Quadratic, curved het.", fontsize=8, loc="left")
        a.set_xticks([5, 10, 15, 30]); a.set_ylim(0, 102); a.set_xlabel("Studies (k)")
    ax.flat[-1].axis("off")
    h, l = ax.flat[0].get_legend_handles_labels()
    ax.flat[-1].legend(h, l, loc="center", frameon=False)
    ax[0, 0].set_ylabel("Coverage (%)"); ax[1, 0].set_ylabel("Coverage (%)")
    fig.tight_layout(); fig.savefig(F / fname, dpi=300); plt.close(fig)
print("knot figures ok")
