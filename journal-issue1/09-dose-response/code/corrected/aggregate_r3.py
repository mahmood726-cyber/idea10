"""Round 3 summaries: results/r3_summary.csv, r3_paired.csv and results/r3_tables.md (tables for the manuscript and supplement).
Run from anywhere. Two-stage results for the equal designs come from results/knots (same seeds, first nr(k) replicates)."""
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
R3 = ROOT / "results" / "r3"
def nr(k):       # blocks complete for ALL settings on disk: replicates 1-50 for k = 5, 15; 1-25 for k = 30 (PLAN_R3_NOTES.md)
    return np.where(k == 30, 25, 50)
MINFIT = 10      # coverage is not tabulated when fewer data sets were fitted (reporting rule added at review)
LAB = {"1_linear": "1 Linear", "2_quadratic": "2 Quadratic", "3_log": "3 Logarithmic", "4_threshold": "4 Threshold",
       "5_ushape": "5 U-shaped", "6_jshape": "6 Kinked increasing", "7_curved_het": "7 Quadratic, curved heterogeneity"}
files = sorted(R3.glob("*.csv"))
r = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
r["scenario"] = r.scenario.astype(str); r["design"] = r.design.astype(str)
r = r[r.rep <= nr(r.k)]
kn = pd.concat([pd.read_csv(f) for f in sorted((ROOT / "results" / "knots").glob("*.csv"))], ignore_index=True)
kn = kn[(kn.rep <= nr(kn.k)) & (kn.method == "two_reml")].copy()
kn["scenario"] = kn.scenario.astype(str); kn["design"] = "A" + kn.design.astype(str); kn["method"] = "two_reml"
a = r[r.design.isin(["A3", "A5"])]
b = r[r.design == "B"]
allr = pd.concat([a, kn, b], ignore_index=True)
keys = ["design", "scenario", "k", "knots", "method"]
rows = []
for key, g in allr.groupby(keys):
    ok = g[g.ok.astype(bool)]; n = len(ok); mse = ok.err2.mean() if n else np.nan
    rows.append(dict(zip(keys, key), n_rep=len(g), n_ok=n,
        coverage=ok["cov"].mean() if n else np.nan, coverage_mcse=ok["cov"].std() / np.sqrt(n) if n > 1 else np.nan,
        width=ok.wid.mean() if n else np.nan, bias=ok.err.mean() if n else np.nan,
        rmse=np.sqrt(mse) if n else np.nan))
s = pd.DataFrame(rows); s.to_csv(ROOT / "results" / "r3_summary.csv", index=False)

# paired: data sets where both two-stage REML and one-stage REML fitted, equal designs, same knots
paired = []
for des in ["A3", "A5"]:
    t = kn[kn.design == des].set_index(["scenario", "k", "rep", "knots"])
    o = r[(r.design == des)].set_index(["scenario", "k", "rep", "knots"])
    j = t[["ok", "cov", "wid", "err2"]].join(o[["ok", "cov", "wid", "err2"]], lsuffix="_two", rsuffix="_one", how="inner")
    j = j[j.ok_two.astype(bool) & j.ok_one.astype(bool)]
    for key, g in j.groupby(level=["scenario", "k", "knots"]):
        d = g.cov_one - g.cov_two
        paired.append(dict(design=des, scenario=key[0], k=key[1], knots=key[2], n_both=len(g),
            cov_two=g.cov_two.mean(), cov_one=g.cov_one.mean(), diff=d.mean(), diff_mcse=d.std() / np.sqrt(len(g)) if len(g) > 1 else np.nan,
            wid_two=g.wid_two.mean(), wid_one=g.wid_one.mean()))
pd.DataFrame(paired).to_csv(ROOT / "results" / "r3_paired.csv", index=False)

def g(design, sc, k, knots, method):
    q = s[(s.design == design) & (s.scenario == sc) & (s.k == k) & (s.knots == knots) & (s.method == method)]
    return q.iloc[0] if len(q) else None
def f(x, pct=True):
    if x is None or x.n_ok < MINFIT: return "-"
    c = x.coverage
    return "-" if not np.isfinite(c) else f"{100 * c:.1f}"
def fit(x): return "-" if x is None else f"{100 * x.n_ok / x.n_rep:.0f}"

out = []
for K in (15,):
    out.append(f"T2_k{K}")
    out.append("| Scenario | 3 doses: 3 knots, two-stage | 3 doses: 4 knots, two-stage | 3 doses: 4 knots, one-stage (fitted %) | 5 doses: 3 knots, two-stage | 5 doses: 3 knots, one-stage | 5 doses: 5 knots, two-stage | 5 doses: 5 knots, one-stage (fitted %) |")
    out.append("|---|---|---|---|---|---|---|---|")
    for sc, lab in LAB.items():
        c = [g("A3", sc, K, 3, "two_reml"), g("A3", sc, K, 4, "two_reml"), g("A3", sc, K, 4, "one_reml"),
             g("A5", sc, K, 3, "two_reml"), g("A5", sc, K, 3, "one_reml"), g("A5", sc, K, 5, "two_reml"), g("A5", sc, K, 5, "one_reml")]
        out.append(f"| {lab} | {f(c[0])} | {f(c[1])} | {f(c[2])} ({fit(c[2])}) | {f(c[3])} | {f(c[4])} | {f(c[5])} | {f(c[6])} ({fit(c[6])}) |")
    out.append("")
# full supplementary table: all k, all equal-design cells, paired subset
out.append("S_equal")
out.append("| Scenario | k | Design | Knots | Two-stage REML coverage | One-stage coverage | One-stage fitted (%) | Both fitted (n) | Paired difference, one minus two (MCSE) | Width two-stage | Width one-stage |")
out.append("|---|---|---|---|---|---|---|---|---|---|---|")
pdf = pd.DataFrame(paired)
for sc, lab in LAB.items():
    for k in (5, 15, 30):
        for des, kl in (("A3", (3, 4)), ("A5", (3, 4, 5))):
            for nk in kl:
                t = g(des, sc, k, nk, "two_reml"); o = g(des, sc, k, nk, "one_reml")
                p = pdf[(pdf.design == des) & (pdf.scenario == sc) & (pdf.k == k) & (pdf.knots == nk)] if len(pdf) else pdf
                ps = "-" if (len(p) == 0 or p.iloc[0].n_both < MINFIT) else f"{100 * p.iloc[0]['diff']:+.1f} ({100 * p.iloc[0]['diff_mcse']:.1f})"
                nb = "0" if len(p) == 0 else str(int(p.iloc[0].n_both))
                wt = "-" if t is None or not np.isfinite(t.width) else f"{t.width:.3f}"
                wo = "-" if o is None or not np.isfinite(o.width) else f"{o.width:.3f}"
                out.append(f"| {lab} | {k} | {int(des[1])} doses | {nk} | {f(t)} | {f(o)} | {fit(o)} | {nb} | {ps} | {wt} | {wo} |")
out.append("")
out.append("T3_unequal")
out.append("| Scenario | k | Two-stage REML, 3 knots | Two-stage MM, 3 knots | Two-stage fixed, 3 knots | One-stage, 3 knots | One-stage, 4 knots (fitted %) | One-stage, 5 knots (fitted %) |")
out.append("|---|---|---|---|---|---|---|---|")
for sc, lab in LAB.items():
    for k in (5, 15, 30):
        c = [g("B", sc, k, 3, "two_reml"), g("B", sc, k, 3, "two_mm"), g("B", sc, k, 3, "two_fixed"), g("B", sc, k, 3, "one_reml"),
             g("B", sc, k, 4, "one_reml"), g("B", sc, k, 5, "one_reml")]
        out.append(f"| {lab} | {k} | {f(c[0])} | {f(c[1])} | {f(c[2])} | {f(c[3])} | {f(c[4])} ({fit(c[4])}) | {f(c[5])} ({fit(c[5])}) |")
out.append("")
(ROOT / "results" / "r3_tables.md").write_text("\n".join(out), encoding="utf-8")
print(len(files), "files;", len(s), "summary rows")
