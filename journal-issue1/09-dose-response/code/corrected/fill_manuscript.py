"""Fills manuscript_template.md -> ../../manuscript.md with tables and numbers computed from results.
Run after aggregate_r3.py, main_tables_r3.py, real_tables.py. Numbers in prose are computed here, not typed."""
from pathlib import Path
import json, re, numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]; res = ROOT / "results"
tpl = (Path(__file__).parent / "manuscript_template.md").read_text(encoding="utf-8")
N = json.load(open(res / "main_numbers.json"))
mt = (res / "main_tables.md").read_text(encoding="utf-8")
def block(tag):
    out, grab = [], False
    for ln in mt.splitlines():
        if ln.strip() == tag: grab = True; continue
        if grab:
            if ln.startswith("|"): out.append(ln)
            elif out: break
    return "\n".join(out)
s = pd.read_csv(res / "r3_summary.csv"); s["scenario"] = s.scenario.astype(str); s["design"] = s.design.astype(str)
d = pd.read_csv(res / "real_curves.csv"); d["w"] = d.hi - d.lo
def pct(x): return f"{x:.0f}%"
def rg(a, b): return f"{a:.1f} to {b:.1f}%"
o = s[s.method == "one_reml"].assign(fit=lambda x: 100 * x.n_ok / x.n_rep)
four = o[(o.knots == 4) & (o.design.isin(["A3", "A5"]))].fit; five = o[(o.knots == 5) & (o.design == "A5")].fit
bl = s[(s.design == "B") & (s.scenario == "1_linear") & (s.method == "two_reml") & (s.knots == 3)].coverage * 100
b4 = o[(o.design == "B") & (o.knots == 4)].fit
def ratio(ds, me):
    g = d[(d.dataset == ds) & (d.knots == 3)].pivot_table(index="dose", columns="method", values="w")
    return float((g[me] / g["two_reml"]).mean())
F = N["fixed3_range"]
rep = {
 "FIXED": f"{F[0]:.1f} to {F[1]:.1f}%",
 "PAIRED_N": f"{N['paired_n']:,}", "PAIRED_MAX": f"{N['paired_absdiff_max_points']:.1f}",
 "ONE4": f"{four.min():.0f} to {four.max():.0f}% (mean {four.mean():.0f}%)" ,
 "ONE5": f"{five.min():.0f} to {five.max():.0f}%",
 "B_LIN": f"{bl.min():.1f} to {bl.max():.1f}%",
 "ONEB4": f"{b4.min():.0f} to {b4.max():.0f}% (mean {b4.mean():.0f}%)",
 "ALC_FIX": f"{ratio('alcohol_crc','two_fixed'):.2f} times", "COF_FIX": f"{ratio('coffee_mort','two_fixed'):.2f} times",
 "COF_MM": f"{ratio('coffee_mort','two_mm'):.2f} times", "COF_ONE": f"{ratio('coffee_mort','one_reml'):.2f} times as wide",
}
# referee additions (12 December 2026): every comparison below is computed, not typed
ks = pd.read_csv(res / "knots_summary.csv"); ks["scenario"] = ks.scenario.astype(str)
t3 = ks[(ks.design == 3) & (ks.knots == 3)].pivot_table(index=["scenario", "k"], columns="method", values="coverage") * 100
sg = lambda a, b: f"{a:+.0f} to {b:+.0f}".replace("-", "−")
jr = pd.concat([t3.two_reml_jr - t3.two_reml, t3.two_reml_jr_floor - t3.two_reml]); mm = t3.two_mm - t3.two_reml
rep["JR_RANGE"] = sg(jr.min(), jr.max()); rep["MM_RANGE"] = sg(mm.min(), mm.max())
raw = pd.concat([pd.read_csv(f) for f in sorted((res / "r3").glob("*.csv"))], ignore_index=True)
raw["scenario"] = raw.scenario.astype(str); raw = raw[raw.rep <= 100]
kr = pd.concat([pd.read_csv(f) for f in sorted((res / "knots").glob("*.csv"))], ignore_index=True)
kr = kr[kr.method == "two_reml"].copy(); kr["scenario"] = kr.scenario.astype(str); kr["design"] = "A" + kr.design.astype(str)
pm = kr.merge(raw[(raw.method == "one_reml") & raw.design.isin(["A3", "A5"])], on=["design", "scenario", "k", "rep", "knots"], suffixes=("_t", "_o"))
pm = pm[pm.ok_t.astype(bool) & pm.ok_o.astype(bool)]
assert len(pm) == N["paired_n"]
rep["DIFF_COV"] = f"{100 * ((pm.cov_o - pm.cov_t).abs() > 1e-9).mean():.1f}% of them"
rep["DIFF_WID"] = f"{100 * ((pm.wid_o / pm.wid_t - 1).abs() > .01).mean():.1f}%"
B = raw[(raw.design == "B") & (raw.knots == 3) & raw.ok.astype(bool)]
ub = B[B.method == "two_reml"].groupby(["scenario", "k"])["cov"].agg(["mean", "std", "count"])
eq = ks[(ks.design == 3) & (ks.knots == 3) & (ks.method == "two_reml")].set_index(["scenario", "k"]).loc[ub.index]
dif = 100 * (ub["mean"] - eq.coverage); se = 100 * np.sqrt(ub["std"] ** 2 / ub["count"] + eq.coverage_mcse ** 2)
rep["U_LOWER"] = f"{int((dif < -2 * se).sum())}"; rep["U_HIGHER"] = f"{int((dif > 2 * se).sum())}"
rep["U_RANGE"] = sg(dif.min(), dif.max())
is5 = dif.index.get_level_values("k") == 5
words = {0: "none", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "all"}
assert (dif[is5] < 0).all()   # the text says "all seven curves"
rep["U5_SIG"] = words[int((dif[is5] < -2 * se[is5]).sum())]
rep["U5_RANGE"] = f"{-dif[is5].max():.1f} to {-dif[is5].min():.1f}"
rep["U1530_SIG"] = words[int((dif[~is5].abs() > 2 * se[~is5]).sum())]; rep["U1530_RANGE"] = sg(dif[~is5].min(), dif[~is5].max())
pv = B.pivot_table(index=["scenario", "k", "rep"], columns="method", values="cov")
jf = (pv.two_reml_jr_floor - pv.two_reml).groupby(level=[0, 1]).agg(["mean", "std", "count"])
rep["JRF_HIGHER"] = f"{int((jf['mean'] > 2 * jf['std'] / np.sqrt(jf['count'])).sum())} of 21"; rep["JRF_MAX"] = f"{100 * jf['mean'].max():.0f}"
mc = lambda q: 100 * q.coverage_mcse.max()
rep["U_MCSE"] = f"{np.ceil(mc(s[(s.design == 'B') & (s.k == 15) & (s.n_ok >= 10)])):.0f}"
rep["ALL_MCSE"] = f"{np.ceil(mc(s[s.n_ok >= 10])):.0f}"
def wd(ds, me, nk=3):
    g = d[(d.dataset == ds) & (d.knots == nk)].pivot_table(index="dose", columns="method", values="w"); return g[me] / g["two_reml"]
rep["ALC_FIX"] = f"{wd('alcohol_crc','two_fixed').mean():.2f} times"; rep["COF_FIX"] = f"{wd('coffee_mort','two_fixed').mean():.2f} times"
rep["COF_ONE"] = f"{wd('coffee_mort','one_reml').mean():.2f} times"
rep["COF_ONE_RANGE"] = f"{wd('coffee_mort','one_reml').min():.2f} to {wd('coffee_mort','one_reml').max():.2f}"
al = d[(d.dataset == "alcohol_crc") & (d.method == "two_reml")].pivot_table(index="dose", columns="knots", values=["logrr", "w"])
rep["ALC4_DIFF"] = f"{(al['logrr'][4] - al['logrr'][3]).abs().max():.2f}"
rep["ALC4_MEAN"] = f"{100 * ((al['w'][4] / al['w'][3]).mean() - 1):.0f}%"; rep["ALC4_MAX"] = f"{(al['w'][4] / al['w'][3]).max():.1f}"
r3 = N["reml3_3_log"]; r1 = N["reml3_1_linear"]
lo4 = min(N["reml4_3doses"][k][0] for k in ("4_threshold", "5_ushape", "6_jshape")); hi4 = max(N["reml4_3doses"][k][1] for k in ("4_threshold", "5_ushape", "6_jshape"))
q5 = ks[(ks.design == 5) & (ks.knots == 5) & (ks.method == "two_reml") & (ks.k == 30)]
fail5 = 100 * (1 - q5.n_ok / q5.n_rep).mean()
kp = pd.read_csv(res / "knot_placement" / "coverage.csv"); kp["scenario"] = kp.scenario.astype(str)
P = ["all_doses_10_50_90", "nonref_doses_10_50_90", "fixed_0_10_50"]
kt = kp.pivot_table(index=["scenario", "k"], columns="placement", values="coverage") * 100
base = ks[(ks.design == 3) & (ks.knots == 3) & (ks.method == "two_reml") & ks.k.isin([5, 15, 30])].set_index(["scenario", "k"]).coverage * 100
assert (kt["all_doses_10_50_90"] - base).abs().max() < 1e-6   # the rerun reproduces the main results
kk = kp[(kp.placement == P[0]) & (kp.k == 15)]
rep["K2"] = f"{kk.knot2.mean():.0f}"; rep["K3"] = f"{kk.knot3.mean():.0f}"
def span(sc, col): x = kt.loc[sc, col]; return f"{x.min():.0f} to {x.max():.0f}%"
lin = kt.loc["1_linear"]
assert lin.min().min() > 92 and all(kt[p].drop("1_linear", level=0).min() < 90 for p in P)
minfit = int(kp.n_ok.min())
rep["KNOT_TEXT"] = (f"Where the three knots were put changed coverage greatly (Table 5). For the linear curve it stayed between {lin.min().min():.1f} and {lin.max().max():.1f}% in all three positions. "
  f"For the logarithmic curve, fixed knots at 0, 10 and 50 raised coverage from {span('3_log', P[0])} to {span('3_log', P[2])}, still short of 95%, whereas percentiles of the non-reference doses lowered it to {span('3_log', P[1])}. "
  f"The same fixed knots lowered coverage for the other non-linear curves, for example from {span('4_threshold', P[0])} to {span('4_threshold', P[2])} for the threshold curve. "
  f"Percentiles of the non-reference doses helped the threshold and kinked curves but not the U-shaped or quadratic curves. With that placement, which has no knot at dose 0, a few data sets could not be fitted (at least {minfit} of 500 were fitted in every setting).")
NAMES = {"1_linear": "1 Linear", "2_quadratic": "2 Quadratic", "3_log": "3 Logarithmic", "4_threshold": "4 Threshold", "5_ushape": "5 U-shaped", "6_jshape": "6 Kinked increasing", "7_curved_het": "7 Quadratic, curved heterogeneity"}
T5 = ["| Scenario | " + " | ".join(f"{n}, k = {k}" for n in ("All doses", "Non-reference", "Fixed") for k in (5, 15, 30)) + " |", "|" + "---|" * 10]
for sc, nm in NAMES.items():
    T5.append(f"| {nm} | " + " | ".join(f"{kt.loc[(sc, k), p]:.0f}" for p in P for k in (5, 15, 30)) + " |")
rep["ABSTRACT_RESULTS"] = (f"With three knots placed at percentiles of all doses, random-effects (restricted maximum likelihood) coverage was {r1[0]:.0f} to {r1[1]:.0f}% for a straight-line truth but {r3[0]:.0f} to {r3[1]:.0f}% for a logarithmic one. "
  f"Fixed knots at doses 0, 10 and 50 gave {span('3_log', P[2])} for the logarithmic curve but lowered coverage for the other non-linear curves. "
  f"With three doses per study, four knots raised coverage for the threshold, U-shaped and kinked curves to {lo4:.0f} to {hi4:.0f}%, but only to {N['reml4_3doses']['3_log'][0]:.0f} to {N['reml4_3doses']['3_log'][1]:.0f}% for the logarithmic curve. "
  f"With five knots and 30 studies, {fail5:.0f}% of data sets could not be fitted even with five doses per study. "
  f"The one-stage model agreed closely when it converged, but did so in {four.min():.0f} to {four.max():.0f}% of data sets with four knots and at most {five.max():.0f}% with five. "
  f"With 5 studies, unequal designs lowered three-knot coverage by {rep['U5_RANGE']} points; with 15 or 30 studies no clear difference was seen. "
  f"In two real data sets, intervals ignoring between-study differences were {wd('coffee_mort','two_fixed').mean():.2f} and {wd('alcohol_crc','two_fixed').mean():.2f} times as wide as random-effects intervals.")
refs = open(Path(__file__).parent / "refs_r3.txt", encoding="utf-8").read().strip()
for k, v in rep.items(): tpl = tpl.replace(f"@@{k}@@", v)
tpl = tpl.replace("@@REFS@@", refs).replace("{{T5}}", "\n".join(T5))
for t in ("T2", "T3", "T4"): tpl = tpl.replace("{{" + t + "}}", block(t))
assert "@@" not in tpl and "{{" not in tpl, re.findall(r"@@\w+@@|\{\{\w+\}\}", tpl)
(ROOT / "manuscript.md").write_text(tpl, encoding="utf-8")
json.dump(rep, open(res / "text_numbers.json", "w"), indent=1)
print("manuscript.md written;", len(tpl.split()), "words total")
