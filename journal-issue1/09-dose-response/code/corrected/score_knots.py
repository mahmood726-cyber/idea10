"""Summaries of the knot-number extension: results/knots_summary.csv, knots_bydose.csv, knots_paired.csv.
Also checks that the three-knot re-run of design A reproduces results/sim exactly."""
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[2]
files = sorted((ROOT / "results" / "knots").glob("*.csv"))
d = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
d["scenario"] = d.scenario.astype(str)
keys = ["design", "scenario", "k", "knots", "method"]
n_rep = d.groupby(keys).rep.nunique()
assert len(files) == 1120 and (n_rep == 500).all(), (len(files), n_rep.min())

rows = []
for key, g in d.groupby(keys):
    ok = g[g.ok.astype(bool)]
    n = len(ok)
    mse = ok.err2.mean()
    rows.append(dict(zip(keys, key), n_rep=len(g), n_ok=n,
                     coverage=ok["cov"].mean(), coverage_mcse=ok["cov"].std() / np.sqrt(n),
                     width=ok.wid.mean(), width_mcse=ok.wid.std() / np.sqrt(n), median_width=ok.wid.median(),
                     bias=ok.err.mean(), bias_mcse=ok.err.std() / np.sqrt(n),
                     rmse=np.sqrt(mse), rmse_mcse=ok.err2.std() / np.sqrt(n) / (2 * np.sqrt(mse))))
s = pd.DataFrame(rows)
s.to_csv(ROOT / "results" / "knots_summary.csv", index=False)

okd = d[d.ok.astype(bool)]
cols = [f"cov{x}" for x in range(10, 101, 10)] + [f"err{x}" for x in range(10, 101, 10)]
bd = okd.groupby(keys)[cols].mean().reset_index()
long = []
for x in range(10, 101, 10):
    t = bd[keys].copy(); t["dose"] = x; t["coverage"] = bd[f"cov{x}"]; t["err"] = bd[f"err{x}"]
    long.append(t)
pd.concat(long).to_csv(ROOT / "results" / "knots_bydose.csv", index=False)

rows = []
w = okd.set_index(["design", "scenario", "k", "method", "rep", "knots"])["cov"].unstack("knots")
for (design, sc, k, m), g in w.groupby(level=[0, 1, 2, 3]):
    for a, b in ((4, 3), (5, 3), (5, 4)):
        if a not in g or g[a].isna().all():
            continue
        diff = (g[a] - g[b]).dropna()
        rows.append(dict(design=design, scenario=sc, k=k, method=m, knots_a=a, knots_b=b, n=len(diff),
                         diff=diff.mean(), mcse=diff.std() / np.sqrt(len(diff))))
pd.DataFrame(rows).to_csv(ROOT / "results" / "knots_paired.csv", index=False)

# reproduction check against the main run
main = pd.concat([pd.read_csv(p) for p in (ROOT / "results" / "sim").glob("*.csv")])
chk = main.merge(s[(s.design == 3) & (s.knots == 3)], on=["scenario", "k", "method"], suffixes=("_main", ""))
assert len(chk) == 140, len(chk)
for v in ("coverage", "coverage_mcse", "bias", "rmse"):
    print("design A, 3 knots vs main run, max difference in", v, float(np.abs(chk[v] - chk[v + "_main"]).max()))
print("max difference in width", float(np.abs(chk.width - chk.mean_width).max()))
fail = s.assign(f=s.n_rep - s.n_ok).groupby(["design", "knots", "method"]).f.sum()
print("failed fits (of 14000 per row):"); print(fail.to_string())
print("max coverage MCSE", s.coverage_mcse.max())
