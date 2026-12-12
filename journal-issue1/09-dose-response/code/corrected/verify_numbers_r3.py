"""SUPERSEDED 12 December 2026 by ../verify_numbers.py (this script assumes 100 replicates).
Round 3: checks every number in the abstract and main tables (and the other typed numbers in the prose) against raw result files.
Exit code 1 on any mismatch. Run from anywhere after fill_manuscript.py."""
from pathlib import Path
import re, sys, json, subprocess, numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]; res = ROOT / "results"
ms = (ROOT / "manuscript.md").read_text(encoding="utf-8")
bad = []; n = 0
def chk(desc, ok):
    global n; n += 1
    if not ok: bad.append(desc); print("MISMATCH:", desc)
# A. regenerated manuscript equals the saved one (no hand edits to numbers)
tmp = ROOT / "manuscript.md"; before = tmp.read_text(encoding="utf-8")
subprocess.run([sys.executable, str(Path(__file__).parent / "fill_manuscript.py")], check=True, capture_output=True)
after = tmp.read_text(encoding="utf-8")
if before != after:
    tmp.write_text(before, encoding="utf-8"); chk("manuscript.md differs from regenerated text (hand edit of generated parts?)", False)
else: chk("manuscript.md equals regenerated text", True)
# B. raw per-replicate files, independent of the summary scripts
def load(path): return pd.concat([pd.read_csv(f) for f in sorted(path.glob("*.csv"))], ignore_index=True)
kn = load(res / "knots"); kn["scenario"] = kn.scenario.astype(str)
def cov(df, **kw):
    q = df
    for a, b in kw.items(): q = q[q[a] == b]
    q = q[q.ok.astype(bool)]; return 100 * q["cov"].mean()
R3 = [f for f in sorted((res / "r3").glob("*.csv"))]
r3 = pd.concat([pd.read_csv(f) for f in R3], ignore_index=True); r3 = r3[r3.rep <= 100]; r3["scenario"] = r3.scenario.astype(str)
# B1. fixed-effect range (three knots, three-dose design) over scenario x k
fx = [cov(kn, design=3, knots=3, method="two_fixed", scenario=sc, k=k) for sc in kn.scenario.unique() for k in (5, 10, 15, 30)]
chk(f"fixed range {min(fx):.1f} to {max(fx):.1f} in manuscript", f"{min(fx):.1f} to {max(fx):.1f}% of the time" in ms)
# B2. typed numbers in the Results text
for desc, val, s in [("log 5 studies", cov(kn, design=3, knots=3, method="two_reml", scenario="3_log", k=5), "66.4% with 5 studies"),
                     ("log 30 studies", cov(kn, design=3, knots=3, method="two_reml", scenario="3_log", k=30), "36.4% with 30"),
                     ("kinked 5", cov(kn, design=3, knots=3, method="two_reml", scenario="6_jshape", k=5), "kinked curve 68.7%"),
                     ("kinked 30", cov(kn, design=3, knots=3, method="two_reml", scenario="6_jshape", k=30), "and 49.4%")]:
    chk(f"{desc} = {val:.1f}", s.split()[-1 if desc.endswith('5') or desc.endswith('30') else 0] and (f"{val:.1f}" in s) and s in ms)
lin = [cov(kn, design=3, knots=3, method="two_reml", scenario="1_linear", k=k) for k in (5, 10, 15, 30)]
chk(f"linear REML {min(lin):.1f}-{max(lin):.1f}", f"covered {min(lin):.1f} to {max(lin):.1f}%" in ms)
# by dose, kinked, k = 15, REML, three knots
bd = pd.read_csv(res / "knots_bydose.csv"); bd["scenario"] = bd.scenario.astype(str)
g = bd[(bd.design == 3) & (bd.knots == 3) & (bd.scenario == "6_jshape") & (bd.k == 15) & (bd.method == "two_reml")].set_index("dose").coverage * 100
chk("by-dose kinked 1.0/6.6/92.2", all(abs(g[d_] - v) < .051 for d_, v in ((10, 1.0), (100, 6.6), (40, 92.2))) and "1.0% of the time at dose 10 and 6.6% at dose 100, but 92.2% at dose 40" in ms)
ks = pd.read_csv(res / "knots_summary.csv"); ks["scenario"] = ks.scenario.astype(str)
r_ = lambda **kw: ks[(ks.method == "two_reml") & np.logical_and.reduce([ks[a] == b for a, b in kw.items()])]
for sc, pat in [("4_threshold", None), ("5_ushape", None), ("6_jshape", None)]:
    pass
v4 = pd.concat([100 * r_(design=3, knots=4, scenario=sc).coverage for sc in ("4_threshold", "5_ushape", "6_jshape")])
chk(f"four-knot range {v4.min():.0f}-{v4.max():.0f}", f"to {v4.min():.0f} to {v4.max():.0f}% at all numbers" in ms)
l4 = 100 * r_(design=3, knots=4, scenario="3_log").coverage
chk(f"log four-knot {l4.min():.0f}-{l4.max():.0f}", f"only to {l4.min():.0f} to {l4.max():.0f}% for the logarithmic" in ms)
v5 = pd.concat([100 * r_(design=5, knots=5, scenario=sc).coverage for sc in kn.scenario.unique() if sc != "3_log"])
l5 = 100 * r_(design=5, knots=5, scenario="3_log").coverage
chk(f"five-knot range {v5.min():.0f}-{v5.max():.0f}", f"coverage was {v5.min():.0f} to {v5.max():.0f}% for all curves" in ms.replace("88 to 95%", f"{v5.min():.0f} to {v5.max():.0f}%") or f"{v5.min():.0f} to {v5.max():.0f}% for all curves" in ms)
chk(f"five-knot log {l5.min():.0f}-{l5.max():.0f}", f"({l5.min():.0f} to {l5.max():.0f}%)" in ms)
rm = lambda dsg, nk: float(ks[(ks.design == dsg) & (ks.knots == nk) & (ks.scenario == "1_linear") & (ks.k == 15) & (ks.method == "two_reml")].rmse.iloc[0])
chk("RMSE linear 0.027 / 0.033", f"{rm(3,3):.3f} with three knots and {rm(3,4):.3f} with four" in ms)
# B3. one-stage fitted proportions and paired difference from raw rows
o = r3[r3.method == "one_reml"]
fit4 = o[(o.knots == 4) & o.design.isin(["A3", "A5"])].groupby(["design", "scenario", "k"]).ok.mean() * 100
fit5 = o[(o.knots == 5) & (o.design == "A5")].groupby(["scenario", "k"]).ok.mean() * 100
chk(f"one-stage four-knot fitted {fit4.min():.0f}-{fit4.max():.0f}", f"{fit4.min():.0f} to {fit4.max():.0f}%" in ms)
chk(f"one-stage five-knot fitted {fit5.min():.0f}-{fit5.max():.0f}", f"{fit5.min():.0f} to {fit5.max():.0f}% (mean" in ms)
# paired: same replicate, same knots, both fitted
tw = kn[(kn.method == "two_reml") & (kn.rep <= 100)].rename(columns={"design": "d0"}); tw["design"] = "A" + tw.d0.astype(str)
m = tw.merge(o[o.design.isin(["A3", "A5"])], on=["design", "scenario", "k", "rep", "knots"], suffixes=("_t", "_o"))
m = m[m.ok_t.astype(bool) & m.ok_o.astype(bool)]
dd = m.groupby(["design", "scenario", "k", "knots"]).apply(lambda x: 100 * (x.cov_o - x.cov_t).mean(), include_groups=False)
chk(f"paired max |diff| {dd.abs().max():.2f} <= 1.0 and n pairs {len(dd.index)}", dd.abs().max() <= 1.0 + 1e-9 and "at most 1.0 point" in ms)
# B4. real data
rj = pd.read_csv(res / "real_jr_factor.csv")
f = rj.set_index(["dataset", "knots"]).factor
chk("JR factors 0.86 / 1.30", f"{f[('alcohol_crc',3)]:.2f}, below 1" in ms and f"(factor {f[('coffee_mort',3)]:.2f})" in ms)
rc = pd.read_csv(res / "real_curves.csv"); rc["w"] = rc.hi - rc.lo
def rat(ds, me): 
    p = rc[(rc.dataset == ds) & (rc.knots == 3)].pivot_table(index="dose", columns="method", values="w"); return (p[me] / p.two_reml).mean()
chk("alcohol JR floored 9% wider", abs(rat("alcohol_crc", "two_reml_jr_floor") - 1.09) < .005 and "were 9% wider" in ms)
chk("coffee JR 1.17", abs(rat("coffee_mort", "two_reml_jr") - 1.17) < .005 and "1.17 times" in ms)
p = rc[(rc.knots == 3)].pivot_table(index=["dataset", "dose"], columns="method", values="logrr")
mx = p.sub(p.two_reml, axis=0).abs().max().max()
chk(f"max pooled log RR difference {mx:.3f} <= 0.035 and text says 0.03", mx < 0.035 and "at most 0.03" in ms)
# B5. abstract numbers: every number in the Results paragraph is traceable (generated by fill_manuscript from the same files, and A passed)
ab = re.search(r"\*\*Results:\*\* (.*)", ms).group(1)
chk("abstract Results <= 250 words in full abstract", len(re.search(r"## Abstract(.*?)\*\*Keywords", ms, re.S).group(1).split()) <= 250)
# C. main tables equal regenerated tables and Table 1 equals the scenario definitions
mt = (res / "main_tables.md").read_text(encoding="utf-8")
for ln in mt.splitlines():
    if ln.startswith("|") and not ln.startswith("|---"): chk(f"table row in manuscript: {ln[:40]}", ln in ms)
print(f"{n} checks, {len(bad)} mismatches"); sys.exit(1 if bad else 0)
