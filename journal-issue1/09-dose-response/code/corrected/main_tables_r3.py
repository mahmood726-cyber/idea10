"""Main-text tables 2-4 and the numbers quoted in abstract/text -> results/main_tables.md, results/main_numbers.json.
Run after aggregate_r3.py."""
from pathlib import Path
import json, numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]; res = ROOT / "results"
ks = pd.read_csv(res / "knots_summary.csv"); ks["scenario"] = ks.scenario.astype(str)
s = pd.read_csv(res / "r3_summary.csv"); s["scenario"] = s.scenario.astype(str); s["design"] = s.design.astype(str)
pr = pd.read_csv(res / "r3_paired.csv"); pr["scenario"] = pr.scenario.astype(str)
LAB = {"1_linear": "1 Linear", "2_quadratic": "2 Quadratic", "3_log": "3 Logarithmic", "4_threshold": "4 Threshold",
       "5_ushape": "5 U-shaped", "6_jshape": "6 Kinked increasing", "7_curved_het": "7 Quadratic, curved heterogeneity"}
def kc(design, sc, k, knots, method="two_reml"):
    q = ks[(ks.design == design) & (ks.scenario == sc) & (ks.k == k) & (ks.knots == knots) & (ks.method == method)]
    return 100 * q.coverage.iloc[0] if len(q) else np.nan
def f1(x): return "-" if not np.isfinite(x) else f"{x:.1f}"
N = {}
out = ["T2", "| Scenario | Fixed effect, 3 knots, k = 15 | REML, 3 knots, k = 5 | REML, 3 knots, k = 15 | REML, 3 knots, k = 30 | REML, 4 knots, 3 doses, k = 15 | REML, 5 knots, 5 doses, k = 15 |", "|---|---|---|---|---|---|---|"]
for sc, lab in LAB.items():
    row = [kc(3, sc, 15, 3, "two_fixed"), kc(3, sc, 5, 3), kc(3, sc, 15, 3), kc(3, sc, 30, 3), kc(3, sc, 15, 4), kc(5, sc, 15, 5)]
    out.append(f"| {lab} | " + " | ".join(f1(v) for v in row) + " |")
out.append("")
# Table 3: fitted percentages, two-stage and one-stage REML, k = 15 (first 100 replicates)
out += ["T3", "| Scenario | 3 doses, 4 knots: two-stage | 3 doses, 4 knots: one-stage | 5 doses, 4 knots: two-stage | 5 doses, 4 knots: one-stage | 5 doses, 5 knots: two-stage | 5 doses, 5 knots: one-stage |", "|---|---|---|---|---|---|---|"]
def fitp(des, sc, k, nk, me):
    q = s[(s.design == des) & (s.scenario == sc) & (s.k == k) & (s.knots == nk) & (s.method == me)]
    return 100 * q.n_ok.iloc[0] / q.n_rep.iloc[0] if len(q) else np.nan
for sc, lab in LAB.items():
    v = [fitp("A3", sc, 15, 4, "two_reml"), fitp("A3", sc, 15, 4, "one_reml"), fitp("A5", sc, 15, 4, "two_reml"),
         fitp("A5", sc, 15, 4, "one_reml"), fitp("A5", sc, 15, 5, "two_reml"), fitp("A5", sc, 15, 5, "one_reml")]
    out.append(f"| {lab} | " + " | ".join(f"{x:.0f}" for x in v) + " |")
out.append("")
# Table 4: unequal designs k = 15
out += ["T4", "| Scenario | Fixed effect | MM | REML | REML + JR floored | One-stage, 4 knots (fitted %) |", "|---|---|---|---|---|---|"]
def b(sc, k, nk, me):
    q = s[(s.design == "B") & (s.scenario == sc) & (s.k == k) & (s.knots == nk) & (s.method == me)]
    return q.iloc[0] if len(q) else None
for sc, lab in LAB.items():
    c = [b(sc, 15, 3, m) for m in ("two_fixed", "two_mm", "two_reml", "two_reml_jr_floor")]; o = b(sc, 15, 4, "one_reml")
    cc = [("-" if x is None or not np.isfinite(x.coverage) else f"{100*x.coverage:.1f}") for x in c]
    oo = "-" if o is None or not np.isfinite(o.coverage) else (f"- ({100*o.n_ok/o.n_rep:.0f})" if o.n_ok < 10 else f"{100*o.coverage:.1f} ({100*o.n_ok/o.n_rep:.0f})")
    out.append(f"| {lab} | " + " | ".join(cc) + f" | {oo} |")
out.append("")
(res / "main_tables.md").write_text("\n".join(out), encoding="utf-8")
# numbers for text
def rng(df, col="coverage"): return float(100 * df[col].min()), float(100 * df[col].max())
d3 = ks[(ks.design == 3) & (ks.knots == 3)]
N["fixed3_range"] = rng(d3[d3.method == "two_fixed"])
for sc in LAB: N[f"reml3_{sc}"] = rng(d3[(d3.method == "two_reml") & (d3.scenario == sc)])
N["reml4_3doses"] = {sc: rng(ks[(ks.design == 3) & (ks.knots == 4) & (ks.method == "two_reml") & (ks.scenario == sc)]) for sc in LAB}
N["reml5_5doses"] = {sc: rng(ks[(ks.design == 5) & (ks.knots == 5) & (ks.method == "two_reml") & (ks.scenario == sc)]) for sc in LAB}
o = s[(s.method == "one_reml")].assign(fit=lambda x: 100 * x.n_ok / x.n_rep)
N["onestage_fit"] = {f"{d}_{k}": [float(v) for v in (g.fit.min(), g.fit.mean(), g.fit.max())] for (d, k), g in o.groupby(["design", "knots"])}
N["paired_absdiff_max_points"] = float(100 * pr["diff"].abs().max()); N["paired_n"] = int(pr.n_both.sum())
N["paired_absdiff_max_by"] = pr.loc[pr["diff"].abs().idxmax(), ["design", "scenario", "k", "knots"]].astype(str).tolist()
u = s[(s.design == "B") & (s.knots == 3)]
for sc in LAB:
    for me in ("two_reml", "two_fixed", "two_mm", "two_reml_jr_floor"):
        N[f"B_{me}_{sc}"] = rng(u[(u.method == me) & (u.scenario == sc)])
json.dump(N, open(res / "main_numbers.json", "w"), indent=1)
print((res / "main_tables.md").read_text(encoding="utf-8")[:1500])
