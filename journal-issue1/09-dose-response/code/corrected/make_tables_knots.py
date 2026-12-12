"""Manuscript Tables 4-6 (Markdown) from results/knots_summary.csv; written to results/knot_tables.md."""
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]
s = pd.read_csv(ROOT / "results" / "knots_summary.csv")
SC = {"1_linear": "1 Linear", "2_quadratic": "2 Quadratic", "3_log": "3 Logarithmic", "4_threshold": "4 Threshold",
      "5_ushape": "5 U-shaped", "6_jshape": "6 Kinked increasing", "7_curved_het": "7 Quadratic, curved heterogeneity"}
COMBOS = [(3, 3), (3, 4), (5, 3), (5, 4), (5, 5)]
r = s[s.method == "two_reml"].set_index(["scenario", "k", "design", "knots"])
out = ["| Scenario | k | 3 doses, 3 knots | 3 doses, 4 knots | 5 doses, 3 knots | 5 doses, 4 knots | 5 doses, 5 knots |",
       "|---|---|---|---|---|---|---|"]
for sc, lab in SC.items():
    for k in (5, 10, 15, 30):
        cells = [f"{100 * r.loc[(sc, k, d, n)].coverage:.1f} ({100 * r.loc[(sc, k, d, n)].coverage_mcse:.1f})" for d, n in COMBOS]
        out.append(f"| {lab} | {k} | " + " | ".join(cells) + " |")
t4 = "\n".join(out)

f = s[s.method == "two_reml"].assign(f=lambda x: x.n_rep - x.n_ok).groupby(["design", "knots", "k"])[["f", "n_rep"]].sum()
out = ["| Studies (k) | 3 doses, 3 knots | 3 doses, 4 knots | 5 doses, 3 knots | 5 doses, 4 knots | 5 doses, 5 knots |", "|---|---|---|---|---|---|"]
for k in (5, 10, 15, 30):
    out.append(f"| {k} | " + " | ".join(f"{100 * f.loc[(d, n, k)].f / f.loc[(d, n, k)].n_rep:.1f}" for d, n in COMBOS) + " |")
t5 = "\n".join(out)

x = s[(s.k == 15) & s.method.isin(["two_reml", "two_mm"])].set_index(["scenario", "design", "knots", "method"])
out = ["| Scenario | Doses, knots | RMSE, REML (MCSE) | Median width, REML | Median width, MM | Coverage %, MM (MCSE) |", "|---|---|---|---|---|---|"]
for sc, lab in SC.items():
    for d, n in COMBOS:
        a, m = x.loc[(sc, d, n, "two_reml")], x.loc[(sc, d, n, "two_mm")]
        out.append(f"| {lab} | {d}, {n} | {a.rmse:.3f} ({a.rmse_mcse:.3f}) | {a.median_width:.3f} | {m.median_width:.3f} | {100 * m.coverage:.1f} ({100 * m.coverage_mcse:.1f}) |")
t6 = "\n".join(out)
(ROOT / "results" / "knot_tables.md").write_text("T4\n" + t4 + "\n\nT5\n" + t5 + "\n\nT6\n" + t6 + "\n", encoding="utf-8")
print("width mcse/mean max", (s.width_mcse / s.width)[s.method == "two_reml"].max(), "bias mcse max", s.bias_mcse[s.method == "two_reml"].max(),
      "rmse mcse max reml", s.rmse_mcse[s.method == "two_reml"].max())
print(t5)
