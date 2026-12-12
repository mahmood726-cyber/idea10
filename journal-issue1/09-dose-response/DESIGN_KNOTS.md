# Design of the knot-number extension (written before it was run)

Written: 2026-12-09 00:00 GMTST. The three-knot results of 8 December were already known; no four- or five-knot result existed.
A pilot checked only feasibility (convergence and time) of a one-stage five-knot fit; no coverage was computed.

**Question.** Does a spline with four or five knots remove the under-coverage seen with three?

**Knot positions** (Harrell's default percentiles, of all doses in the data set, reference doses included):
3 knots 10, 50, 90; 4 knots 5, 35, 65, 95; 5 knots 5, 27.5, 50, 72.5, 95.

**Design A (the main design: reference plus 3 doses per study).** Same 28 cells, same seeds, so the same data sets as the main run.
Three knots (re-run; must reproduce the saved results exactly) and four knots (3 coefficients from 3 contrasts), two-stage.
Five knots need 4 coefficients per study and cannot be fitted in two stages. Pilot: dosresmeta one-stage REML with an
unstructured 4 x 4 covariance matrix reached its limit of 500 iterations without converging in 30 of 30 data sets. Not run.

**Design B (reference plus 5 doses per study).** Everything else as design A. Needed so that 3, 4 and 5 knots can all be
fitted in two stages to identical data. Seeds 20261209 + 100000 x cell + replicate.

**Replicates** 500 per cell, as in the main run. **Methods** the same five second-stage methods.
**Performance** coverage, width, bias, RMSE, averaged over doses 10 to 100, each with a Monte Carlo standard error (MCSE);
paired differences in coverage between knot numbers on identical data sets, with MCSE.
**Failures** a data set that cannot be fitted (singular first stage, error, or REML non-convergence) is counted and excluded for that method.
**No other changes** after seeing results.
