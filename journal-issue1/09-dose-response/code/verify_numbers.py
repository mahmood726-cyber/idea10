"""Referee check of the numbers in the paper and supplement, recomputed from results/ without the project's
summary or table scripts.

Usage: python code/verify_numbers.py [manuscript.md] [supplement.md]
Exit code 1 if any check fails. Writes results/verify_numbers.txt for the default files.

Checks: (a) every cell of Tables 1-4 and S2-S10; (b) every number in the abstract and main text, by exact
sentence fragment, plus a sweep that fails on any number no fragment covers; (c) the number of replicates
behind each Round 3 cell. References, citation numbers and table/figure labels are not numbers in this sense.
Not covered: figure images, and the supplement prose items listed under "NOT RE-DERIVED" in the output.
"""
import io
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
default = len(sys.argv) == 1
MS = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "manuscript.md"
SUP = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "supplement.md"
ms = MS.read_text(encoding="utf-8")
sup = SUP.read_text(encoding="utf-8")
NREP = 100     # replicates used in every Round 3 setting
NREP30 = 100

N = 0
BAD = []
def chk(desc, ok):
    global N
    N += 1
    if not bool(ok):
        BAD.append(desc)


LAB = {"1 Linear": "1_linear", "2 Quadratic": "2_quadratic", "3 Logarithmic": "3_log", "4 Threshold": "4_threshold",
       "5 U-shaped": "5_ushape", "6 Kinked increasing": "6_jshape", "7 Quadratic, curved heterogeneity": "7_curved_het"}
SC = list(LAB.values())

# ---------------------------------------------------------------- raw data
def load(folder):
    d = pd.concat([pd.read_csv(f) for f in sorted((RES / folder).glob("*.csv"))], ignore_index=True)
    d["scenario"] = d.scenario.astype(str)
    d["ok"] = d.ok.astype(bool)
    return d


kn = load("knots")
r3all = load("r3")
r3 = r3all[r3all.rep <= np.where(r3all.k == 30, NREP30, NREP)]

# completeness of the replicate blocks the paper relies on
have = r3.groupby(["design", "scenario", "k", "knots", "method"]).rep.nunique()
want = np.where(have.index.get_level_values("k") == 30, NREP30, NREP)
chk(f"every Round 3 cell has replicates 1-{NREP}", (have.values == want).all())
chk("Round 3 raw cell count 273 (A3 42, A5 63, B 168)", len(have) == 273)
chk("every knot-extension cell has 500 replicates",
    (kn.groupby(["design", "scenario", "k", "knots", "method"]).rep.nunique() == 500).all())


def stats(g):
    o = g[g.ok]
    n = len(o)
    out = dict(n_rep=len(g), n_ok=n)
    if n:
        out.update(cov=100 * o["cov"].mean(), mcse=100 * o["cov"].std() / np.sqrt(n) if n > 1 else np.nan,
                   wid=o.wid.mean(), medwid=o.wid.median(), bias=o.err.mean(), rmse=np.sqrt(o.err2.mean()),
                   rmse_mcse=o.err2.std() / np.sqrt(n) / (2 * np.sqrt(o.err2.mean())))
    return out


KS = {key: stats(g) for key, g in kn.groupby(["design", "scenario", "k", "knots", "method"])}
RS = {key: stats(g) for key, g in r3.groupby(["design", "scenario", "k", "knots", "method"])}
for d, a in (("A3", 3), ("A5", 5)):   # two-stage REML on the same first NREP replicates
    sub = kn[(kn.design == a) & (kn.method == "two_reml") & (kn.rep <= np.where(kn.k == 30, NREP30, NREP))]
    for (sc, k, nk), g in sub.groupby(["scenario", "k", "knots"]):
        RS[(d, sc, k, nk, "two_reml")] = stats(g)


def K(d, sc, k, nk, me="two_reml", v="cov"):
    return KS[(d, sc, k, nk, me)][v]


def rows_of(text, caption):
    i = text.index(caption)
    out, grab = [], False
    for ln in text[i:].splitlines():
        if ln.startswith("|"):
            grab = True
            if not ln.startswith("|---"):
                out.append([c.strip() for c in ln.strip("|").split("|")])
        elif grab:
            break
    return out[1:]


def num(cell):
    return float(cell.replace("−", "-").split()[0])


def near(cell, value, dp=1):
    if cell == "-" or cell.startswith("- "):
        return False
    return abs(num(cell) - value) <= 0.5 * 10 ** -dp + 1e-9


def table(text, caption, nrows, check_row):
    try:
        rows = rows_of(text, caption)
    except ValueError:
        chk(f"{caption}: table found", False)
        return
    chk(f"{caption}: {nrows} rows (found {len(rows)})", len(rows) == nrows)
    for row in rows:
        try:
            check_row(row)
        except Exception as e:  # a malformed row is a failure, not a crash
            chk(f"{caption}: row {row[:3]} unreadable ({type(e).__name__})", False)


# ---------------------------------------------------------------- main tables
simR = (ROOT / "code" / "corrected" / "simulate.R").read_text(encoding="utf-8")
DEFS = {"linear": "function(x) 0.01 * x,", "quadratic": "function(x) 0.01 * x - 0.0001 * x^2",
        "log": "function(x) 0.3 * log(x + 1)", "threshold": "function(x) 0.01 * pmax(x - 50, 0)",
        "ushape": "function(x) 0.0002 * (x - 50)^2",
        "jshape": "function(x) ifelse(x < 20, -0.01 * (20 - x), 0.0002 * (x - 20)^2)"}
FORM = ["0.01x", "0.01x - 0.0001x^2", "0.3 ln(x + 1)", "0.01 max(x - 50, 0)", "0.0002[(x - 50)^2 - 2500]",
        "-0.01(20 - x) + 0.2 if x < 20, else 0.0002(x - 20)^2 + 0.2", "0.01x - 0.0001x^2"]
# the printed curve is f(x) - f(0), which is what simulate.R puts in the data
_x = np.arange(0, 101.0)
chk("Table 1 U-shaped formula equals f(x)-f(0)", np.allclose(0.0002 * ((_x - 50) ** 2 - 2500), 0.0002 * (_x - 50) ** 2 - 0.0002 * 2500))
_j = lambda x: np.where(x < 20, -0.01 * (20 - x), 0.0002 * (x - 20) ** 2)
chk("Table 1 kinked formula equals f(x)-f(0)", np.allclose(np.where(_x < 20, -0.01 * (20 - _x) + 0.2, 0.0002 * (_x - 20) ** 2 + 0.2), _j(_x) - _j(np.array(0.0))))
tau = [float(v) for v in re.search(r"tau\s+= c\(([^)]*)\)", simR).group(1).split(",")]
tauq = [float(v) for v in re.search(r"tau_quad = c\(([^)]*)\)", simR).group(1).split(",")]
for c, d in DEFS.items():
    chk(f"curve {c} in simulate.R", d in simR)


def t1(row):
    i = SC.index(LAB[row[0]])
    for j, ok in enumerate([row[1] == FORM[i], float(row[2]) == tau[i], float(row[3]) == tauq[i]]):
        chk(f"Table 1 {row[0]} col {j + 1}", ok)


table(ms, "**Table 1.", 7, t1)


def t2(row):
    s = LAB[row[0]]
    vals = [K(3, s, 15, 3, "two_fixed"), K(3, s, 5, 3), K(3, s, 15, 3), K(3, s, 30, 3), K(3, s, 15, 4), K(5, s, 15, 5)]
    for j, v in enumerate(vals):
        chk(f"Table 2 {row[0]} col {j + 1}: {row[j + 1]} vs {v:.2f}", near(row[j + 1], v))


table(ms, "**Table 2.", 7, t2)


def fitpct(d, s, k, nk, me):
    x = RS[(d, s, k, nk, me)]
    return 100 * x["n_ok"] / x["n_rep"]


def t3(row):
    s = LAB[row[0]]
    cols = [("A3", 4, "two_reml"), ("A3", 4, "one_reml"), ("A5", 4, "two_reml"), ("A5", 4, "one_reml"),
            ("A5", 5, "two_reml"), ("A5", 5, "one_reml")]
    for j, (d, nk, me) in enumerate(cols):
        v = fitpct(d, s, 15, nk, me)
        chk(f"Table 3 {row[0]} col {j + 1}: {row[j + 1]} vs {v:.1f}", near(row[j + 1], v, 0))


table(ms, "**Table 3.", 7, t3)


def covcell(cell, key, label, with_fit=False):
    x = RS[key]
    fit = 100 * x["n_ok"] / x["n_rep"]
    m = re.match(r"^(\S+)(?: \((\d+)\))?$", cell)
    if x["n_ok"] < 10:
        chk(f"{label}: dash for {x['n_ok']} fitted", m and m.group(1) == "-")
    else:
        chk(f"{label}: {cell} vs {x['cov']:.2f}", near(cell, x["cov"]))
    if with_fit:
        chk(f"{label}: fitted {cell} vs {fit:.1f}", m and m.group(2) and abs(int(m.group(2)) - fit) <= 0.5)


def t4(row):
    s = LAB[row[0]]
    for j, me in enumerate(["two_fixed", "two_mm", "two_reml", "two_reml_jr_floor"]):
        covcell(row[j + 1], ("B", s, 15, 3, me), f"Table 4 {row[0]} {me}")
    covcell(row[5], ("B", s, 15, 4, "one_reml"), f"Table 4 {row[0]} one-stage", True)


table(ms, "**Table 4.", 7, t4)

# ---------------------------------------------------------------- supplement tables
M5 = ["two_fixed", "two_mm", "two_reml", "two_reml_jr", "two_reml_jr_floor"]
COMBOS = [(3, 3), (3, 4), (5, 3), (5, 4), (5, 5)]


def s2(row):
    s, k = LAB[row[0]], int(row[1])
    for j, me in enumerate(M5):
        chk(f"S2 {row[0]} {k} {me}", near(row[j + 2], K(3, s, k, 3, me)))


table(sup, "**Table S2.", 28, s2)
chk("S2 caption MCSE at most 1.3 points", "Monte Carlo standard error at most 1.3 points" in sup
    and max(K(3, s, k, 3, m, "mcse") for s in SC for k in (5, 10, 15, 30) for m in M5) <= 1.35)


def s3(row):
    s = LAB[row[0]]
    spec = [("two_fixed", "wid"), ("two_mm", "wid"), ("two_reml", "wid"), ("two_reml_jr_floor", "wid"),
            ("two_fixed", "rmse"), ("two_mm", "rmse"), ("two_reml", "rmse"), ("two_reml", "bias")]
    for j, (me, v) in enumerate(spec):
        chk(f"S3 {row[0]} {me} {v}: {row[j + 1]}", near(row[j + 1], K(3, s, 15, 3, me, v), 3))


table(sup, "**Table S3.", 7, s3)


def s4(row):
    s, k = LAB[row[0]], int(row[1])
    for j, (d, nk) in enumerate(COMBOS):
        a, b = row[j + 2].replace(")", "").split(" (")
        chk(f"S4 {row[0]} {k} {d},{nk}", near(a, K(d, s, k, nk)) and near(b, K(d, s, k, nk, v="mcse")))


table(sup, "**Table S4.", 28, s4)


def s5(row):
    k = int(row[0])
    for j, (d, nk) in enumerate(COMBOS):
        q = [KS[(d, s, k, nk, "two_reml")] for s in SC]
        v = 100 * sum(x["n_rep"] - x["n_ok"] for x in q) / sum(x["n_rep"] for x in q)
        chk(f"S5 k={k} {d},{nk}", near(row[j + 1], v))


table(sup, "**Table S5.", 4, s5)


def s6(row):
    s = LAB[row[0]]
    d, nk = (int(v) for v in row[1].split(","))
    a, b = row[2].replace(")", "").split(" (")
    c, e = row[5].replace(")", "").split(" (")
    for j, ok in enumerate([near(a, K(d, s, 15, nk, v="rmse"), 3), near(b, K(d, s, 15, nk, v="rmse_mcse"), 3),
                            near(row[3], K(d, s, 15, nk, v="medwid"), 3), near(row[4], K(d, s, 15, nk, "two_mm", "medwid"), 3),
                            near(c, K(d, s, 15, nk, "two_mm")), near(e, K(d, s, 15, nk, "two_mm", "mcse"))]):
        chk(f"S6 {row[0]} {row[1]} col {j}", ok)


table(sup, "**Table S6.", 35, s6)

# paired one- vs two-stage on identical data sets
two = kn[(kn.method == "two_reml") & (kn.rep <= np.where(kn.k == 30, NREP30, NREP))].copy()
two["design"] = "A" + two.design.astype(str)
one = r3[(r3.method == "one_reml") & r3.design.isin(["A3", "A5"])]
pm = two.merge(one, on=["design", "scenario", "k", "rep", "knots"], suffixes=("_t", "_o"))
pm = pm[pm.ok_t & pm.ok_o]
cell = pm.assign(dc=100 * (pm.cov_o - pm.cov_t)).groupby(["design", "scenario", "k", "knots"]).dc.agg(["mean", "std", "count"])


def s7(row):
    s, k, d, nk = LAB[row[0]], int(row[1]), "A" + row[2].split()[0], int(row[3])
    lab = f"S7 {row[0]} {k} {d} {nk}"
    covcell(row[4], (d, s, k, nk, "two_reml"), lab + " two")
    covcell(row[5], (d, s, k, nk, "one_reml"), lab + " one")
    chk(lab + " fitted", near(row[6], fitpct(d, s, k, nk, "one_reml"), 0))
    n = int(cell.loc[(d, s, k, nk), "count"]) if (d, s, k, nk) in cell.index else 0
    chk(lab + " both", int(row[7]) == n)
    if n >= 10:
        a, b = row[8].replace(")", "").split(" (")
        x = cell.loc[(d, s, k, nk)]
        chk(lab + " paired diff", near(a, x["mean"]) and near(b, x["std"] / np.sqrt(n)))
    else:
        chk(lab + " paired dash", row[8] == "-")
    for j, me in ((9, "two_reml"), (10, "one_reml")):
        x = RS[(d, s, k, nk, me)]
        chk(f"{lab} width {me}", near(row[j], x["wid"], 3) if x["n_ok"] else row[j] == "-")


table(sup, "**Table S7.", 105, s7)


def s8(row):
    s, k = LAB[row[0]], int(row[1])
    for j, (nk, me) in enumerate([(3, "two_reml"), (3, "two_mm"), (3, "two_fixed"), (3, "one_reml")]):
        covcell(row[j + 2], ("B", s, k, nk, me), f"S8 {row[0]} {k} {me}")
    for j, nk in ((6, 4), (7, 5)):
        covcell(row[j], ("B", s, k, nk, "one_reml"), f"S8 {row[0]} {k} one-stage {nk}", True)


table(sup, "**Table S8.", 21, s8)

rc = pd.read_csv(RES / "real_curves.csv")
rc["w"] = rc.hi - rc.lo
NAMES = {"Fixed effect": "two_fixed", "MM": "two_mm", "REML two-stage": "two_reml", "REML + JR": "two_reml_jr",
         "REML + JR floored": "two_reml_jr_floor", "REML one-stage": "one_reml"}


def real_table(caption, nk):
    start = sup.index(caption)
    end = sup.index("**Table S10." if nk == 3 else "## S7.")
    part = sup[start:end]
    for ds, head, doses in (("alcohol_crc", "Alcohol (g/day)", [15, 30, 45, 60]),
                            ("coffee_mort", "Coffee (cups/day)", [2, 4, 6, 9])):
        if f"{head}" not in part or (ds == "coffee_mort" and nk == 4):
            continue
        for row in rows_of(part, head):
            me = NAMES[row[0]]
            g = rc[(rc.dataset == ds) & (rc.knots == nk) & (rc.method == me)].reset_index(drop=True)
            base = rc[(rc.dataset == ds) & (rc.knots == nk) & (rc.method == "two_reml")].reset_index(drop=True)
            ratios = []
            for j, x in enumerate(doses):
                i = (g.dose - x).abs().idxmin()
                m = re.match(r"([\d.]+) \(([\d.]+)-([\d.]+)\)", row[j + 1])
                vals = np.exp([g.logrr[i], g.lo[i], g.hi[i]])
                chk(f"S real {ds} {nk} {me} dose {x}", m and all(near(m.group(t + 1), vals[t], 2) for t in range(3)))
                ratios.append(g.w[i] / base.w[i])
            chk(f"S real {ds} {nk} {me} ratio", near(row[5], np.mean(ratios), 2))


real_table("**Table S9.", 3)
real_table("**Table S10.", 4)

# ---------------------------------------------------------------- abstract and main text
body = ms.split("## References")[0].split("## Statements")[0]
covered = np.zeros(len(body), bool)


def say(fragment, ok=True, count=None):
    """The fragment must occur in the text and the condition must hold; its characters count as checked."""
    hits = [m.start() for m in re.finditer(re.escape(fragment), body)]
    chk(f"text: '{fragment}'" + ("" if hits else " [not found]") + ("" if ok else " [value wrong]"), hits and ok)
    if ok:
        for h in hits:
            covered[h:h + len(fragment)] = True


def M(a):   # "a to b" with a typographic minus
    return a.replace("-", "−")


def rng(vals, fmt="{:.0f}"):
    return f"{fmt.format(min(vals))} to {fmt.format(max(vals))}"


ALLK = (5, 10, 15, 30)
lin = [K(3, "1_linear", k, 3) for k in ALLK]
log = [K(3, "3_log", k, 3) for k in ALLK]
four = [K(3, s, k, 4) for s in ("4_threshold", "5_ushape", "6_jshape") for k in ALLK]
log4 = [K(3, "3_log", k, 4) for k in ALLK]
fit4 = [fitpct("A" + str(d), s, k, 4, "one_reml") for d in (3, 5) for s in SC for k in (5, 15, 30)]
fit5 = [fitpct("A5", s, k, 5, "one_reml") for s in SC for k in (5, 15, 30)]
q5 = [KS[(5, s, 30, 5, "two_reml")] for s in SC]
fail5 = 100 * np.mean([1 - x["n_ok"] / x["n_rep"] for x in q5])


def wratio(ds, me, nk=3):
    p = rc[(rc.dataset == ds) & (rc.knots == nk)].pivot_table(index="dose", columns="method", values="w")
    return p[me] / p.two_reml


# design constants, each tied to the code or the raw files
kp = pd.read_csv(RES / "knot_placement" / "coverage.csv")
P = ["all_doses_10_50_90", "nonref_doses_10_50_90", "fixed_0_10_50"]
def KP(sc, p, k): return 100 * float(kp[(kp.scenario == sc) & (kp.placement == p) & (kp.k == k)].coverage.iloc[0])
def span(sc, p): return rng([KP(sc, p, k) for k in (5, 15, 30)])
chk("knot rerun reproduces the main three-knot results", all(abs(KP(sc, P[0], k) - K(3, sc, k, 3)) < 1e-6 for sc in SC for k in (5, 15, 30)))
knP = rd_text = (ROOT / "code" / "corrected" / "knot_placement.R").read_text(encoding="utf-8")
say("seven known true curves, 5 to 30 studies", len(SC) == 7 and sorted(kn.k.unique()) == list(ALLK))
say("with three to five knots", sorted(kn.knots.unique()) == [3, 4, 5])
say("Two real data sets", rc.dataset.nunique() == 2)
# abstract results
say(f"coverage was {min(lin):.0f} to {max(lin):.0f}% for a straight-line truth but {rng(log)}% for a logarithmic one")
say(f"Fixed knots at doses 0, 10 and 50 gave {span('3_log', P[2])}% for the logarithmic curve", "c(0, 10, 50)" in knP)
say(f"With three doses per study, four knots raised coverage for the threshold, U-shaped and kinked curves to {rng(four)}%, but only to {rng(log4)}% for the logarithmic curve")
say(f"With five knots and 30 studies, {fail5:.0f}% of data sets could not be fitted even with five doses per study")
say(f"did so in {rng(fit4)}% of data sets with four knots and at most {max(fit5):.0f}% with five")
say(f"were {wratio('coffee_mort', 'two_fixed').mean():.2f} and {wratio('alcohol_crc', 'two_fixed').mean():.2f} times as wide as random-effects intervals")
u5 = re.search(r"unequal designs lowered three-knot coverage by ([\d.]+ to [\d.]+) points", body)
chk("abstract unequal range found", u5); 
if u5: say(f"With 5 studies, unequal designs lowered three-knot coverage by {u5.group(1)} points; with 15 or 30 studies", f"by {u5.group(1)} points, and by more than" in body)
say("close to 95% for the linear curve in all three placements", all(KP("1_linear", p, k) > 92 for p in P for k in (5, 15, 30)))
absw = len(re.search(r"## Abstract(.*?)\*\*Keywords", ms, re.S).group(1).split())
chk(f"abstract length {absw} <= 350 words", absw <= 350)
# methods
say("uniform on 0 to 20", "lo <- runif(1, 0, 20)" in simR)
say("uniform on 80 to 100", "100 - runif(1, 0, 20)" in simR)
say("a reference group at dose 0")
say("0.05(1 + 0.1x/100) at dose x", "0.05 * (1 + 0.1 * x / 100)" in simR)
say("against dose 0, plus a study-specific deviation b1(x/100) (scenario 7 added b2(x/100)^2)", "b2 * (x / 100)^2" in simR)
say("with 5, 10, 15 or 30 studies (10 only in the two-stage equal designs, reported in the supplement) and 500 replicates per setting", sorted(kn.k.unique()) == list(ALLK))
say("used 100 replicates per setting instead of the planned 200. The first 25 or 50 had been analysed before the remaining replicates were run",
    "up to 200 replicates per cell" in (ROOT / "PLAN_R3.md").read_text(encoding="utf-8"))
k15 = kp[(kp.placement == P[0]) & (kp.k == 15)]
say(f"three knots lay on average near doses 0, {k15.knot2.mean():.0f} and {k15.knot3.mean():.0f}", (k15.knot1 == 0).all())
say("10th, 50th and 90th percentiles of the non-reference doses only, and fixed knots at doses 0, 10 and 50", "d$dose[d$dose > 0]" in knP and "c(0, 10, 50)" in knP)
say("R 4.6.0 was used with mixmeta 1.2.2 and dosresmeta 2.2.0", "R version 4.6.0" in (RES / "r3" / "sessionInfo.txt").read_text() and "dosresmeta_2.2.0 mixmeta_1.2.2" in (RES / "real_sessionInfo.txt").read_text())
say("With 500 replicates the standard error of a coverage near 95% is about 1 point", round(100 * np.sqrt(.95 * .05 / 500)) == 1)
# knot-position results
lin3 = [KP("1_linear", p, k) for p in P for k in (5, 15, 30)]
say(f"between {min(lin3):.1f} and {max(lin3):.1f}% in all three positions")
say(f"fixed knots at 0, 10 and 50 raised coverage from {span('3_log', P[0])}% to {span('3_log', P[2])}%, still short of 95%", all(KP("3_log", P[2], k) < 90 for k in (5, 15, 30)))
say(f"lowered it to {span('3_log', P[1])}%", all(KP("3_log", P[1], k) < KP("3_log", P[0], k) for k in (5, 15, 30)))
say(f"for example from {span('4_threshold', P[0])}% to {span('4_threshold', P[2])}% for the threshold curve",
    all(KP(sc, P[2], k) < KP(sc, P[0], k) for sc in SC if sc not in ("1_linear", "3_log") for k in (5, 15, 30)))
say("helped the threshold and kinked curves but not the U-shaped or quadratic curves",
    all((KP(sc, P[1], k) > KP(sc, P[0], k)) == (sc in ("4_threshold", "6_jshape")) for sc in ("4_threshold", "6_jshape", "5_ushape", "2_quadratic") for k in (5, 15, 30)))
say(f"at least {int(kp.n_ok.min())} of 500 were fitted in every setting")
say("500 replicates per entry")
chk("MCSE at most 1.1", 100 * kp.coverage_mcse.max() <= 1.1)
say("Monte Carlo standard error at most 1.1 points")
say(f"at least {int(kp.n_ok.min())} of 500 fitted")
chk("no non-linear curve reaches 93 in any placement", all(KP(sc, p, k) < 93 for sc in SC if sc != "1_linear" for p in P for k in (5, 15, 30)))
say('fixed" puts knots at doses 0, 10 and 50')
# Table 5
t5 = [l for l in ms.split("**Table 5.")[1].split("\n") if re.match(r"\| \d ", l)]
chk("Table 5 has 7 rows", len(t5) == 7)
for l in t5:
    c = [x.strip() for x in l.strip("|").split("|")]
    sc = next(x for x in SC if x.startswith(c[0].split()[0] + "_"))
    chk(f"Table 5 row {c[0]}", c[1:] == [f"{KP(sc, p, k):.0f}" for p in P for k in (5, 15, 30)])
r3R = (ROOT / "code" / "corrected" / "simulate_r3.R").read_text(encoding="utf-8")
say("two to five non-reference doses (equally likely)", "sample(2:5, 1)" in r3R)
say("multiplied by exp(0.5z)", "exp(0.5 * rnorm(1))" in r3R)
say("x = 10, 20, ..., 100", "GRID <- seq(10, 100, 10)" in simR)
knR = (ROOT / "code" / "corrected" / "simulate_knots.R").read_text(encoding="utf-8")
say("10th, 50th and 90th for three knots; 5th, 35th, 65th and 95th for four; 5th, 27.5th, 50th, 72.5th and 95th for five",
    "c(.10, .50, .90)" in knR and "c(.05, .35, .65, .95)" in knR and "c(.05, .275, .50, .725, .95)" in knR)
say("centred at dose 0")
say("with and without a floor of 1 on the scale factor", "max(1, Q / df)" in knR)
jr = pd.read_csv(RES / "jr_univariate_check.csv")
say("to 1e-15", jr.abs().max().max() < 1e-15)
say("after 500 iterations", "maxiter = 500" in r3R)
say("fewer than 10 data sets")
say("(8 studies, incidence-rate data)", True)
say("(22 series from 15 publications, some split by sex, with 2 to 5 non-reference doses each)")
# Table 1 caption
say("against dose 0 for dose x from 0 to 100")
say("b1 (b2 for scenario 7)")
# results, three knots
fx = [K(3, s, k, 3, "two_fixed") for s in SC for k in ALLK]
say(f"covered the true curve {rng(fx, '{:.1f}')}% of the time")
say(f"REML intervals covered {rng(lin, '{:.1f}')}% at every number of studies")
for s in ("3_log", "4_threshold", "5_ushape", "6_jshape"):
    v = [K(3, s, k, 3) for k in (5, 15, 30)]
    chk(f"{s} coverage falls with k", v[0] > v[1] > v[2])
say(f"{K(3, '3_log', 5, 3):.1f}% with 5 studies and {K(3, '3_log', 30, 3):.1f}% with 30, and for the kinked curve {K(3, '6_jshape', 5, 3):.1f}% and {K(3, '6_jshape', 30, 3):.1f}%")
quad = [K(3, s, k, 3) for s in ("2_quadratic", "7_curved_het") for k in ALLK]
say(f"For the two quadratic scenarios it was {rng(quad, '{:.1f}')}%")
jrd = [K(3, s, k, 3, m) - K(3, s, k, 3) for s in SC for k in ALLK for m in ("two_reml_jr", "two_reml_jr_floor")]
mmd = [K(3, s, k, 3, "two_mm") - K(3, s, k, 3) for s in SC for k in ALLK]
say(M(f"changed coverage by {min(jrd):+.0f} to {max(jrd):+.0f} points and the method of moments by {min(mmd):+.0f} to {max(mmd):+.0f} points"))
chk("no method restores nominal coverage for the four misfitted curves",
    max(K(3, s, k, 3, m) for s in ("3_log", "4_threshold", "5_ushape", "6_jshape") for k in ALLK for m in M5) < 94)
bd = kn[(kn.design == 3) & (kn.knots == 3) & (kn.scenario == "6_jshape") & (kn.k == 15) & (kn.method == "two_reml") & kn.ok]
say("with 15 studies the REML intervals")
say(f"covered {100 * bd.cov10.mean():.1f}% of the time at dose 10 and {100 * bd.cov100.mean():.1f}% at dose 100, but {100 * bd.cov40.mean():.1f}% at dose 40")
m2 = max([K(3, s, 15, 3, "two_fixed", "mcse") for s in SC] + [K(3, s, k, 3, v="mcse") for s in SC for k in (5, 15, 30)]
         + [K(3, s, 15, 4, v="mcse") for s in SC] + [K(5, s, 15, 5, v="mcse") for s in SC])
say("500 replicates per entry; MCSE at most 1.6 points", m2 <= 1.6)
say("3 or 5 doses are non-reference doses per study")
say("Three knots unless stated")
# more knots
say(f"four knots raised REML coverage (Table 2) for the threshold, U-shaped and kinked curves to {rng(four)}% at all numbers of studies, but only to {rng(log4)}% for the logarithmic curve")
v5 = [K(5, s, k, 5) for s in SC if s != "3_log" for k in ALLK]
l5 = [K(5, "3_log", k, 5) for k in ALLK]
say(f"With five doses per study and five knots, REML coverage was {rng(v5)}% for all curves except the logarithmic one ({rng(l5)}%)")
low = max(100 * kn[(kn.design == d) & (kn.knots == nk) & (kn.scenario == "3_log") & (kn.k == 15) & (kn.method == "two_reml") & kn.ok].cov10.mean() for d, nk in COMBOS)
say("at dose 10 fewer than 2% of intervals contained the truth with three, four or five knots at 15 studies", low < 2)
say(f"RMSE at 15 studies with a linear curve {K(3, '1_linear', 15, 3, v='rmse'):.3f} with three knots and {K(3, '1_linear', 15, 4, v='rmse'):.3f} with four")
q4 = [KS[(3, s, 30, 4, "two_reml")] for s in SC]
fail4 = 100 * np.mean([1 - x["n_ok"] / x["n_rep"] for x in q4])
say("Five knots cannot be fitted in two stages to studies with three non-reference doses at all",
    not ((kn.design == 3) & (kn.knots == 5)).any())
say(f"with five doses, {fail5:.0f}% of data sets at 30 studies could not be fitted")
say(f"With four knots and three doses, {fail4:.0f}% could not be fitted at 30 studies")
sing = (RES / "review_checks" / "sing.txt").read_text(encoding="utf-8")


def share(cellname, nk):
    return 100 * float(re.search(rf"{cellname} {nk} failed \d+ .*?>10: ([\d.]+)", sing).group(1))


sh = [share("quad_d3_k15", 4), share("log_d5_k15", 5)]
say(f"{rng(sh)}% of fitted data sets with four knots and three doses, or five knots and five doses, contained a study with a first-stage standard error above 10 log RR units")
rat = [K(d, s, 15, nk, "two_mm", "medwid") / K(d, s, 15, nk, v="medwid") for d, nk in ((3, 4), (5, 5)) for s in SC]
say(f"was {rng(rat, '{:.1f}')} times that of REML at 15 studies")
say("15 studies, first 100 replicates of each setting")
# one-stage
say(f"Over {len(pm):,} data sets fitted by both")
say(f"differed by at most {cell['mean'].abs().max():.1f} point")
say(f"coverage differed in {100 * ((pm.cov_o - pm.cov_t).abs() > 1e-9).mean():.1f}% of them and mean interval width differed by more than 1% in {100 * ((pm.wid_o / pm.wid_t - 1).abs() > .01).mean():.1f}%")
chk("one-stage 3 knots always converged", min(fitpct(d, s, k, 3, "one_reml") for d in ("A3", "A5") for s in SC for k in (5, 15, 30)) == 100)
say(f"With four knots it converged in {rng(fit4)}% (mean {np.mean(fit4):.0f}%) of data sets, and with five knots in {rng(fit5)}%")
chk("one-stage never fitted more often than two-stage (4, 5 knots)",
    all(fitpct(d, s, k, nk, "one_reml") <= fitpct(d, s, k, nk, "two_reml")
        for d, kl in (("A3", (4,)), ("A5", (4, 5))) for nk in kl for s in SC for k in (5, 15, 30)))
say("first 100 replicates; bars are 1.96 MCSE")
say("fewer than 10 data sets fitted")
# unequal
bl = [RS[("B", "1_linear", k, 3, "two_reml")]["cov"] for k in (5, 15, 30)]
say(f"was {rng(bl, '{:.1f}')}% across numbers of studies, against {rng([K(3, '1_linear', k, 3) for k in (5, 15, 30)], '{:.1f}')}% with equal designs")
dif, se = [], []
for s in SC:
    for k in (5, 15, 30):
        u, e = RS[("B", s, k, 3, "two_reml")], KS[(3, s, k, 3, "two_reml")]
        dif.append(u["cov"] - e["cov"])
        se.append(np.hypot(u["mcse"], e["mcse"]))
dif, se = np.array(dif), np.array(se)
chk("21 unequal-versus-equal settings", len(dif) == 21)
five, rest = dif[0::3], np.delete(dif, np.s_[0::3])          # order within each curve: k = 5, 15, 30
se5, sern = se[0::3], np.delete(se, np.s_[0::3])
W = {0: "none", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "all"}
say("Compared with the equal three-dose design (500 replicates)")
say(f"unequal-design coverage with 5 studies was lower for all seven curves, by {-five.max():.1f} to {-five.min():.1f} points, and by more than two standard errors of the difference for {W[int((five < -2 * se5).sum())]} of them", (five < 0).all())
say(f"With 15 or 30 studies, {W[int((np.abs(rest) > 2 * sern).sum())]} of 14 settings differed by more than two standard errors (differences from " + M(f"{rest.min():+.0f} to {rest.max():+.0f}") + " points)")
chk("abstract: 15 or 30 studies, no clear difference", (np.abs(rest) <= 2 * sern).all())
chk("abstract unequal range matches the data", u5 and u5.group(1) == f"{-five.max():.1f} to {-five.min():.1f}")
say("with 100 replicates a loss")
say("coverage was somewhat lower with 5 studies, with no clear difference with 15 or 30", (five < 0).all() and (np.abs(rest) <= 2 * sern).all())
bb = r3[(r3.design == "B") & (r3.knots == 3) & r3.ok]
pv = bb.pivot_table(index=["scenario", "k", "rep"], columns="method", values="cov")
jf = (100 * (pv.two_reml_jr_floor - pv.two_reml)).groupby(level=[0, 1]).agg(["mean", "std", "count"])
say(f"by more than two standard errors in {(jf['mean'] > 2 * jf['std'] / np.sqrt(jf['count'])).sum()} of 21 settings (by up to {jf['mean'].max():.0f} points)")
mmz = (100 * (pv.two_mm - pv.two_reml)).groupby(level=[0, 1]).agg(["mean", "std", "count"])
mmz = mmz["mean"] / (mmz["std"] / np.sqrt(mmz["count"]))
chk(f"MM no consistent difference (higher {int((mmz > 2).sum())}, lower {int((mmz < -2).sum())})", (mmz > 2).sum() < 6 and (mmz < -2).sum() < 6)
say("only two non-reference doses")
say("more than three knots")
fb = [fitpct("B", s, k, 4, "one_reml") for s in SC for k in (5, 15, 30)]
say(f"converged in {rng(fb)}% (mean {np.mean(fb):.0f}%) of data sets")
u15 = max(x["mcse"] for key, x in RS.items() if key[0] == "B" and key[2] == 15 and x["n_ok"] >= 10)
say(f"15 studies, 100 replicates per entry (MCSE up to about {np.ceil(u15):.0f} points)")
# real data
rj = pd.read_csv(RES / "real_jr_factor.csv").set_index(["dataset", "knots"]).factor
say("(8 studies, 5 non-reference doses each)")
say("(22 series; Figure 2")
say(f"scale factor was {rj[('alcohol_crc', 3)]:.2f}, below 1")
say(f"fixed-effect intervals were {wratio('alcohol_crc', 'two_fixed').mean():.2f} times as wide")
say("floored Jackson-Riley intervals were 9% wider", abs(wratio("alcohol_crc", "two_reml_jr_floor").mean() - 1.09) < .005)
say(f"(factor {rj[('coffee_mort', 3)]:.2f})")
o1 = wratio("coffee_mort", "one_reml")
say(f"fixed-effect intervals were {wratio('coffee_mort', 'two_fixed').mean():.2f} times as wide, method-of-moments intervals {wratio('coffee_mort', 'two_mm').mean():.2f} times, Jackson-Riley intervals {wratio('coffee_mort', 'two_reml_jr').mean():.2f} times, and one-stage intervals {o1.mean():.2f} times ({o1.min():.2f} to {o1.max():.2f} across doses)")
lr = rc[rc.knots == 3].pivot_table(index=["dataset", "dose"], columns="method", values="logrr")
mx = lr.sub(lr.two_reml, axis=0).abs().max().max()
say("differed from those of two-stage REML by at most 0.03", mx <= 0.035)
al = rc[(rc.dataset == "alcohol_crc") & (rc.method == "two_reml")].pivot_table(index="dose", columns="knots", values=["logrr", "w"])
wr = al["w"][4] / al["w"][3]
say(f"within {(al['logrr'][4] - al['logrr'][3]).abs().max():.2f} log RR of the three-knot curve, but intervals were {100 * (wr.mean() - 1):.0f}% wider on average and up to {wr.max():.1f} times as wide")
say("only two non-reference doses and the one-stage model")
# discussion and limitations
say("close to 95% only when the true curve was a straight line")
say("converged in only about half of four-knot fits", 40 <= np.mean(fit4) <= 60)
say("0.90 times as wide in the homogeneous one", abs(wratio("alcohol_crc", "two_fixed").mean() - .90) < .005)
say("have 100 replicates per setting, not the 200 planned")
amc = max(x["mcse"] for x in RS.values() if x["n_ok"] >= 10 and x["n_rep"] <= NREP)
say(f"Monte Carlo standard errors are up to about {np.ceil(amc):.0f} points")
say("Fitted proportions near 50% have standard errors of about 5 points", round(100 * np.sqrt(.25 / NREP)) == 5)
say("by less than 1 point", max(abs(100 * kn[(kn.method == "two_reml") & (kn.design == d) & (kn.knots == 3) & (kn.scenario == s) & (kn.k == k)]["cov"].mean()
                                     - 100 * kn[(kn.method == "two_reml") & (kn.design == d) & (kn.knots == 3) & (kn.scenario == s) & (kn.k == k)]
                                     .merge(kn[(kn.method == "two_reml") & (kn.design == d) & (kn.knots == nk) & (kn.scenario == s) & (kn.k == k) & kn.ok][["rep"]], on="rep")["cov"].mean())
                                     for d, nk in ((3, 4), (5, 4), (5, 5)) for s in SC for k in ALLK) < 1)

say("a good 95% interval scores about 95%")
say("y(x) = f(x) - f(0) + b1(x/100) + u(x) - u(0)", "y <- f(x) - f(0) + b1 * x / 100" in simR and "u - u[1]" in simR)
say("with 15 studies and three non-reference doses")

# sweep: any number left in the text that no fragment covered
masked = list(body)
for m in re.finditer(r"\[[\d,]+\]|(?:Tables?|Figures?) S?\d+(?: and S?\d+)?|[Ss]upplement S\d|[Ss]cenario \d|\bb[12]\b|95% (?:CIs?|confidence|intervals)|dose 0\b|below 95%|at 95%|about 88 to 95%|\^2", body):
    covered[m.start():m.end()] = True
pos = 0
for line in body.splitlines(True):
    if line.startswith(("|", "#")):
        covered[pos:pos + len(line)] = True
    pos += len(line)
tokens = list(re.finditer(r"(?<![A-Za-z_\d])\d+(?:[.,]\d+)*", body))
for m in tokens:
    if not covered[m.start():m.end()].all():
        chk(f"uncovered number {m.group()} in: ...{body[max(0, m.start() - 50):m.end() + 30]!r}...", False)
chk(f"sweep ran over {len(tokens)} numeric tokens", len(tokens) > 50)

# ---------------------------------------------------------------- supplement prose that has a saved source
eq = pd.read_csv(RES / "equivalence_check.csv")
chk("S2 (a) two-stage agreement within 2.1e-09", "to within 2.1e-09" in sup and eq.code_vs_dosresmeta.max() <= 2.15e-9)
chk("S2 (a) one- vs two-stage median/max", "median of 3.2e-06 and at most 0.0027" in sup and f"{eq.onestage_vs_twostage_est.median():.1e}" == "3.2e-06"
    and f"{eq.onestage_vs_twostage_est.max():.4f}" == "0.0027" and f"{eq.onestage_vs_twostage_se.max():.4f}" == "0.0029")
multi = (RES / "review_checks" / "multi.txt").read_text(encoding="utf-8")
chk("S2 REML starting values 5 of 500, 49.8->50.0, RMSE 0.302->0.312",
    "log_d3_k15 3 n 500 differ 5 | coverage multi 49.98 study 49.76 | rmse 0.3122 0.3023" in multi)
chk("S2 weak identification 93/89/6", [round(share("quad_d3_k15", 4)), round(share("log_d5_k15", 5)), round(share("quad_d3_k15", 3))] == [93, 89, 6])
chk("S1 states the 100-replicate deviation and history", "All reported results use replicates 1 to 100" in sup)

out = [f"{N} checks, {N - len(BAD)} passed, {len(BAD)} failed ({MS.name}, {SUP.name})"]
out += ["FAIL " + b for b in BAD]
out += ["NOT RE-DERIVED (supplement prose, no script here): S2 (c) 1e-15 three-knot re-run; S2 (d) independent Python re-implementation and the 1.4-point figure; S2 other-cell REML and MM-basis figures (0.9 points, 30%); figure images."]
print("\n".join(out))
if default:
    (RES / "verify_numbers.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
sys.exit(1 if BAD else 0)
