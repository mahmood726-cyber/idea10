"""Real-data tables from results/real_curves.csv and real_jr_factor.csv -> results/real_tables.md (and a summary dict via import)."""
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]
d = pd.read_csv(ROOT / "results" / "real_curves.csv"); d["w"] = d.hi - d.lo
NAMES = {"two_fixed": "Fixed effect", "two_mm": "MM", "two_reml": "REML two-stage", "two_reml_jr": "REML + JR", "two_reml_jr_floor": "REML + JR floored", "one_reml": "REML one-stage"}
DOSES = {"alcohol_crc": [15, 30, 45, 60], "coffee_mort": [2, 4, 6, 9]}
def at(g, x):
    return g.iloc[(g.dose - x).abs().argsort().iloc[0]]
def table(knots=3):
    out = []
    for ds, lab in (("alcohol_crc", "Alcohol (g/day) and colorectal cancer"), ("coffee_mort", "Coffee (cups/day) and all-cause mortality")):
        out.append(f"{lab}, {knots} knots. Relative risk against dose 0 (95% CI); width ratio = CI width on the log scale divided by that of two-stage REML.")
        out.append("")
        out.append("| Method | " + " | ".join(f"Dose {x}" for x in DOSES[ds]) + " | Width ratio (mean over the four doses) |")
        out.append("|---|" + "---|" * (len(DOSES[ds]) + 1))
        base = d[(d.dataset == ds) & (d.knots == knots) & (d.method == "two_reml")]
        for me, nm in NAMES.items():
            g = d[(d.dataset == ds) & (d.knots == knots) & (d.method == me)]
            if g.empty: continue
            cells = []; ratios = []
            for x in DOSES[ds]:
                r = at(g, x); b = at(base, x)
                cells.append(f"{np.exp(r.logrr):.2f} ({np.exp(r.lo):.2f}-{np.exp(r.hi):.2f})"); ratios.append(r.w / b.w)
            out.append(f"| {nm} | " + " | ".join(cells) + f" | {np.mean(ratios):.2f} |")
        out.append("")
    return "\n".join(out)
if __name__ == "__main__":
    txt = "R3_3\n" + table(3) + "\nR3_4\n" + table(4)
    (ROOT / "results" / "real_tables.md").write_text(txt, encoding="utf-8"); print(txt)
