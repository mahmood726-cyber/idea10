# Plan for Round 3 (written 10 December 2026, before any Round 3 run)

Hashes of this file and of the Round 3 scripts are in PLAN_R3.sha256, recorded before the runs.
Status of earlier work: the main three-knot design was fixed before it was run; the four- and five-knot
extension (DESIGN_KNOTS.md) was specified after the three-knot results were known, so it stays labelled **post hoc**.
Everything below was specified after both sets of results were known, so all of it is also post hoc.
Only feasibility (time per fit, convergence on a handful of data sets) was looked at before this plan.

## Question (single)
Do pointwise 95% confidence intervals from spline dose-response meta-analysis contain the true curve, and does
using more knots or a one-stage model help?

## Additions
**A. One-stage comparator** (`code/corrected/simulate_r3.R`, part A). dosresmeta 2.2.0, `proc = "1stage"`, REML,
unstructured between-study covariance, user-supplied within-study covariance, natural cubic spline centred at dose 0,
normal-theory pointwise intervals. Same data sets as the existing runs (same generator, same seeds, first R replicates):
equal design with 3 non-reference doses (seed 20261208 + 100000 j + r; 3 and 4 knots) and with 5 non-reference doses
(seed 20261209 + 100000 j + r; 3, 4 and 5 knots). Knots as in the existing runs. Seven scenarios; k = 5, 15, 30.
Measures: coverage, mean width, bias, RMSE, with Monte Carlo SEs; non-convergence counted (convergence flag from dosresmeta,
or any error). Compared with two-stage REML on the same data sets.

**B. Unequal designs** (part B). Same curves and heterogeneity as Table 1 of the manuscript. Each study draws its number of
non-reference doses uniformly from {2, 3, 4, 5} and a precision multiplier m = exp(0.5 z), z standard normal
(standard errors 0.05 m (1 + 0.1 x / 100)). Seed 20261210 + 100000 j + r. Fitted: two-stage fixed effect, MM, REML,
REML + floored Jackson-Riley (3 knots only, because studies with two doses cannot support more in two stages; failures counted),
and one-stage REML with 3, 4 and 5 knots. Seven scenarios; k = 5, 15, 30.

**C. Real data** (`code/corrected/real_data.R`). Open datasets shipped with dosresmeta: alcohol_crc (alcohol and colorectal cancer,
eight studies) and coffee_mort (coffee and all-cause mortality). Provenance and licence: the package documentation
(GPL-2 / GPL-3 package; data described in Crippa and Orsini 2016 and Orsini 2012). Methods as in the simulation: 3 and 4 knots at
the same percentile rule, two-stage fixed/MM/REML/REML + floored JR and one-stage REML. Outputs: pooled RR at chosen doses with CIs and
the ratio of CI widths between methods. There is no truth, so only agreement between methods is reported.

## Replicates and rules fixed now
- Part A: up to 200 replicates per cell (the first 200 of the existing 500 seeds). If a timing pilot shows that this takes more than about
  8 hours on 4 cores, the number of replicates is reduced to 100 for all cells (not cell by cell), and this is reported.
- Part B: 200 replicates per cell, reduced to 100 under the same rule.
- No setting is changed after seeing results. Non-fitted data sets are excluded from that method and counted.
- A tolerance-based failure rule (R solve default) is kept as in the extension.

## Manuscript changes
Main text cut to about 2,500-3,000 words; 3 main tables and at most 3 figures; the remaining tables and the detailed methods of the
checks move to supplement.md / supplement.docx. Numbers in abstract and main tables are generated or checked by script
(`code/corrected/verify_numbers_r3.py`).
