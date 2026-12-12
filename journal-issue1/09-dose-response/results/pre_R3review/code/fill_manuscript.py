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
 "ONE5": f"{five.min():.0f} to {five.max():.0f}% (mean {five.mean():.1f}%)",
 "B_LIN": f"{bl.min():.1f} to {bl.max():.1f}%",
 "ONEB4": f"{b4.min():.0f} to {b4.max():.0f}% (mean {b4.mean():.0f}%)",
 "ALC_FIX": f"{ratio('alcohol_crc','two_fixed'):.2f} times", "COF_FIX": f"{ratio('coffee_mort','two_fixed'):.2f} times",
 "COF_MM": f"{ratio('coffee_mort','two_mm'):.2f} times", "COF_ONE": f"{ratio('coffee_mort','one_reml'):.2f} times as wide",
}
r3 = N["reml3_3_log"]; r6 = N["reml3_6_jshape"]; r1 = N["reml3_1_linear"]
lo4 = min(N["reml4_3doses"][k][0] for k in ("4_threshold", "5_ushape", "6_jshape")); hi4 = max(N["reml4_3doses"][k][1] for k in ("4_threshold", "5_ushape", "6_jshape"))
rep["ABSTRACT_RESULTS"] = (f"With three knots, REML intervals covered the true curve {r1[0]:.0f} to {r1[1]:.0f}% of the time for a linear curve but {r3[0]:.0f} to {r3[1]:.0f}% for a logarithmic curve. "
  f"Four knots raised coverage for the threshold, U-shaped and kinked curves to {lo4:.0f} to {hi4:.0f}%, but not for the logarithmic curve ({N['reml4_3doses']['3_log'][0]:.0f} to {N['reml4_3doses']['3_log'][1]:.0f}%), and many data sets could not be fitted in two stages because studies had too few doses. "
  f"A one-stage model gave the same intervals when it converged, but it converged in only about half of four-knot fits and almost never with five knots. Unequal dose layouts and precision lowered coverage further. "
  f"In real data, interval width differed between methods by up to a factor of {1/ratio('coffee_mort','two_fixed'):.0f}.")
refs = open(Path(__file__).parent / "refs_r3.txt", encoding="utf-8").read().strip()
for k, v in rep.items(): tpl = tpl.replace(f"@@{k}@@", v)
tpl = tpl.replace("@@REFS@@", refs)
for t in ("T2", "T3", "T4"): tpl = tpl.replace("{{" + t + "}}", block(t))
assert "@@" not in tpl and "{{" not in tpl, re.findall(r"@@\w+@@|\{\{\w+\}\}", tpl)
(ROOT / "manuscript.md").write_text(tpl, encoding="utf-8")
json.dump(rep, open(res / "text_numbers.json", "w"), indent=1)
print("manuscript.md written;", len(tpl.split()), "words total")
