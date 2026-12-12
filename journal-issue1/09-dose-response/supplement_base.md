# Supplement: Do pointwise confidence intervals from spline dose-response meta-analysis cover the true curve? A simulation study

## S1. Pre-specification and plan

The three-knot design (seven scenarios, k = 5, 10, 15, 30, five second-stage methods, 500 replicates, seeds 20261208 + 100000 j + r for cell j and replicate r) was fixed before it was run. The knot extension (four and five knots; five non-reference doses per study; seeds 20261209 + 100000 j + r; 500 replicates) was specified in writing, with a time stamp, on 9 December 2026, after the three-knot results were known and before any four- or five-knot result existed. The one-stage comparison, the unequal designs and the real-data analysis were specified in a plan file on 10 December 2026 (hashes of the plan and of the simulation script were recorded before the runs); they are post hoc with respect to all earlier results. The plan fixed 200 replicates per cell for the one-stage and unequal designs, k = 5, 15 and 30, and a rule for reducing replicates if the run was too slow. No setting of the data generation or estimators was changed after results were seen.

**Deviations from the plan.** (1) Replicates. The plan fixed 200 per setting and allowed a reduction to 100 only if the run was projected to exceed 8 hours; the projection was about 5 hours, but 100 were done. They were run in two sittings with the same script and seeds. The first sitting, on 10 December 2026, was stopped for lack of computing time; a note written then stated that 100 replicates had been completed for all settings. A check of the result files on 12 December found only replicates 1 to 50 for settings with 5 or 15 studies and 1 to 25 for all settings with 30 studies, and the paper was revised to those numbers. The missing replicates were then run on 12 December. The extension to 100 was therefore made after the smaller set of results had been seen; the target of 100 was the one fixed in the plan, and no setting was changed. All tables, figures and text use replicates 1 to 100 for every setting. Some settings also have replicates 176 to 200, which are not used. (2) A second pool of workers ran the same tasks in reverse order to save time. (3) Added after the runs: coverage is not tabulated when fewer than 10 data sets were fitted. The plan, hashes, scripts and result files are in the repository (to be confirmed by the owner).

## S2. Software, seeds and numerical checks

R 4.6.0 with mixmeta 1.2.2, dosresmeta 2.2.0, metafor 5.0.1, splines and parallel; Python 3.13 with pandas, numpy and matplotlib for tables and figures. Seeds as in S1; the unequal designs used 20261210 + 100000 j + r. Session information is stored with each result set.

Agreement checks. (a) In 100 simulated data sets with k = 5, 10 or 15, the two-stage code used here agreed with the dosresmeta two-stage analysis to within 2.1e-09 and the dosresmeta one-stage and two-stage REML estimates differed by a median of 3.2e-06 and at most 0.0027 on the log RR scale (standard errors, at most 0.0029). (b) With one coefficient per study, the Jackson-Riley code equals the metafor Knapp-Hartung interval to within 1e-15 in 200 simulated data sets; the multivariate case was not compared with independent software. (c) The three-knot re-run on the same seeds reproduced the main run to 1e-15 in coverage, bias, RMSE and width. (d) An independent Python re-implementation of the estimators, applied to data regenerated from the seeds in six cells, matched fixed-effect and REML results replicate by replicate apart from a few data sets where the first stage was ill conditioned; a separate run with a new random-number generator and seeds gave coverage within 1.4 points of the reported values in the cells repeated.

Two limits of the software. First, REML can have more than one local maximum: for the logarithmic curve, three knots and 15 studies, trying several starting values changed the solution in 5 of 500 data sets that mixmeta had reported as converged (REML coverage changed from 49.8 to 50.0% and RMSE from 0.302 to 0.312); in six other cells at most one data set changed. Second, when the moment estimate of the between-study covariance matrix is not positive semi-definite it is truncated, and the result then depends on the spline parameterisation. The MM results are for the natural spline basis of the R splines package; with the other parameterisation coverage in the cells checked differed by up to 0.9 points and interval width in single data sets by up to about 30%.

Weak identification. In a check of selected cells at k = 15, at least one study had a first-stage standard error above 10 log RR units somewhere on its own curve in 93% of fitted data sets with four knots and three doses (quadratic scenario), in 89% with five knots and five doses (logarithmic scenario), and in 6% with three knots and three doses (quadratic scenario).

Failure rule. A data set was not fitted if any study's first-stage coefficients could not be estimated, as decided by the default numerical tolerance of the R function solve (typically all doses of a study on one side of an interior knot). Every failure in the equal designs was a first-stage failure (one further data set failed only in the Jackson-Riley factor); REML never reported non-convergence in the two-stage analysis. One-stage non-convergence is the optimiser's own flag after 500 iterations.

## S3. Tables from the three-knot analysis and the knot extension

**Table S2. Coverage (%) of pointwise 95% confidence intervals, averaged over ten doses.** 500 replicates per row; Monte Carlo standard error at most 1.3 points. JR, Jackson-Riley; MM, method of moments.

| Scenario | k | Fixed | MM | REML | REML+JR | REML+JR floored |
|---|---|---|---|---|---|---|
| 1 Linear | 5 | 86.1 | 94.7 | 93.1 | 91.9 | 96.7 |
| 1 Linear | 10 | 85.9 | 95.3 | 94.2 | 94.0 | 95.8 |
| 1 Linear | 15 | 85.5 | 95.1 | 94.2 | 94.0 | 95.2 |
| 1 Linear | 30 | 84.8 | 94.6 | 94.0 | 93.4 | 94.7 |
| 2 Quadratic | 5 | 62.3 | 88.7 | 87.8 | 88.0 | 92.3 |
| 2 Quadratic | 10 | 64.0 | 91.5 | 91.5 | 91.2 | 93.3 |
| 2 Quadratic | 15 | 63.0 | 91.4 | 90.5 | 90.5 | 92.1 |
| 2 Quadratic | 30 | 58.9 | 89.1 | 88.4 | 88.4 | 89.5 |
| 3 Logarithmic | 5 | 29.5 | 60.5 | 66.4 | 73.3 | 74.2 |
| 3 Logarithmic | 10 | 24.6 | 52.5 | 59.5 | 67.8 | 67.8 |
| 3 Logarithmic | 15 | 21.6 | 45.1 | 49.8 | 60.4 | 60.4 |
| 3 Logarithmic | 30 | 15.9 | 33.0 | 36.4 | 43.7 | 43.7 |
| 4 Threshold | 5 | 57.6 | 86.4 | 86.0 | 87.4 | 91.2 |
| 4 Threshold | 10 | 53.5 | 84.6 | 84.0 | 84.8 | 87.0 |
| 4 Threshold | 15 | 47.4 | 80.0 | 78.7 | 79.7 | 81.7 |
| 4 Threshold | 30 | 37.9 | 69.5 | 68.9 | 70.6 | 71.5 |
| 5 U-shaped | 5 | 59.3 | 85.6 | 84.8 | 85.7 | 89.6 |
| 5 U-shaped | 10 | 58.5 | 85.7 | 85.1 | 85.3 | 87.6 |
| 5 U-shaped | 15 | 53.3 | 82.7 | 81.8 | 82.3 | 84.0 |
| 5 U-shaped | 30 | 49.1 | 77.5 | 76.9 | 77.0 | 78.3 |
| 6 Kinked increasing | 5 | 41.0 | 69.5 | 68.7 | 73.3 | 76.4 |
| 6 Kinked increasing | 10 | 35.6 | 60.1 | 60.3 | 63.5 | 64.5 |
| 6 Kinked increasing | 15 | 31.7 | 54.4 | 54.9 | 57.0 | 57.5 |
| 6 Kinked increasing | 30 | 25.8 | 48.8 | 49.4 | 51.2 | 51.4 |
| 7 Quadratic, curved heterogeneity | 5 | 59.6 | 89.5 | 88.3 | 89.3 | 92.4 |
| 7 Quadratic, curved heterogeneity | 10 | 56.2 | 90.5 | 90.2 | 90.4 | 92.5 |
| 7 Quadratic, curved heterogeneity | 15 | 56.8 | 92.5 | 92.2 | 92.3 | 93.7 |
| 7 Quadratic, curved heterogeneity | 30 | 52.7 | 89.1 | 88.9 | 88.9 | 89.9 |

**Table S3. Interval width, root mean squared error and bias at 15 studies.** Log relative risk units, averaged over ten doses.

| Scenario | Width, fixed | Width, MM | Width, REML | Width, REML+JR floored | RMSE, fixed | RMSE, MM | RMSE, REML | Bias, REML |
|---|---|---|---|---|---|---|---|---|
| 1 Linear | 0.071 | 0.102 | 0.095 | 0.101 | 0.028 | 0.028 | 0.027 | -0.001 |
| 2 Quadratic | 0.071 | 0.151 | 0.146 | 0.155 | 0.052 | 0.052 | 0.051 | +0.010 |
| 3 Logarithmic | 0.071 | 0.243 | 0.355 | 0.430 | 0.182 | 0.229 | 0.302 | -0.186 |
| 4 Threshold | 0.071 | 0.152 | 0.148 | 0.157 | 0.054 | 0.056 | 0.056 | -0.014 |
| 5 U-shaped | 0.071 | 0.154 | 0.149 | 0.158 | 0.072 | 0.074 | 0.074 | -0.019 |
| 6 Kinked increasing | 0.071 | 0.160 | 0.159 | 0.174 | 0.107 | 0.126 | 0.126 | -0.065 |
| 7 Quadratic, curved heterogeneity | 0.071 | 0.178 | 0.174 | 0.184 | 0.060 | 0.058 | 0.058 | +0.011 |

**Table S4. Coverage (%) of REML intervals by number of knots and of non-reference doses per study.** Monte Carlo standard error in parentheses. 500 replicates per entry, less those not fitted (Table S5).

| Scenario | k | 3 doses, 3 knots | 3 doses, 4 knots | 5 doses, 3 knots | 5 doses, 4 knots | 5 doses, 5 knots |
|---|---|---|---|---|---|---|
| 1 Linear | 5 | 93.1 (0.8) | 94.2 (0.6) | 93.2 (0.8) | 93.7 (0.7) | 94.2 (0.6) |
| 1 Linear | 10 | 94.2 (0.7) | 94.5 (0.6) | 93.7 (0.7) | 94.4 (0.6) | 94.8 (0.6) |
| 1 Linear | 15 | 94.2 (0.7) | 94.0 (0.7) | 94.5 (0.7) | 94.8 (0.6) | 94.6 (0.6) |
| 1 Linear | 30 | 94.0 (0.7) | 94.3 (0.6) | 94.0 (0.8) | 94.3 (0.6) | 94.5 (0.7) |
| 2 Quadratic | 5 | 87.8 (0.9) | 89.1 (0.8) | 86.7 (1.1) | 88.7 (1.0) | 88.6 (0.9) |
| 2 Quadratic | 10 | 91.5 (0.8) | 92.4 (0.7) | 90.0 (0.8) | 91.6 (0.8) | 92.5 (0.8) |
| 2 Quadratic | 15 | 90.5 (0.7) | 92.0 (0.7) | 89.1 (0.9) | 92.3 (0.8) | 94.1 (0.7) |
| 2 Quadratic | 30 | 88.4 (0.7) | 93.3 (0.6) | 86.5 (0.8) | 91.1 (0.8) | 93.7 (1.0) |
| 3 Logarithmic | 5 | 66.4 (0.9) | 74.3 (1.0) | 59.8 (0.9) | 74.4 (0.8) | 80.7 (0.8) |
| 3 Logarithmic | 10 | 59.5 (0.8) | 76.3 (0.7) | 49.0 (0.8) | 71.7 (0.7) | 80.3 (0.8) |
| 3 Logarithmic | 15 | 49.8 (0.7) | 75.8 (0.7) | 41.2 (0.6) | 67.5 (0.7) | 78.5 (0.8) |
| 3 Logarithmic | 30 | 36.4 (0.4) | 69.3 (0.7) | 32.8 (0.4) | 59.7 (0.6) | 75.4 (1.2) |
| 4 Threshold | 5 | 86.0 (0.9) | 89.0 (0.9) | 86.1 (1.1) | 90.5 (0.9) | 91.2 (0.8) |
| 4 Threshold | 10 | 84.0 (0.8) | 91.2 (0.8) | 82.5 (0.9) | 92.9 (0.7) | 93.1 (0.7) |
| 4 Threshold | 15 | 78.7 (0.9) | 91.4 (0.7) | 77.7 (0.9) | 92.4 (0.7) | 93.3 (0.7) |
| 4 Threshold | 30 | 68.9 (0.7) | 90.7 (0.8) | 68.0 (0.7) | 90.1 (0.7) | 92.1 (0.9) |
| 5 U-shaped | 5 | 84.8 (0.9) | 88.1 (0.8) | 83.3 (1.0) | 87.8 (0.9) | 89.1 (0.8) |
| 5 U-shaped | 10 | 85.1 (0.8) | 89.9 (0.8) | 82.0 (0.8) | 87.8 (0.8) | 90.2 (0.9) |
| 5 U-shaped | 15 | 81.8 (0.7) | 88.5 (0.7) | 80.0 (0.7) | 87.1 (0.8) | 91.5 (0.9) |
| 5 U-shaped | 30 | 76.9 (0.6) | 86.9 (0.6) | 73.9 (0.6) | 83.3 (0.6) | 93.2 (0.7) |
| 6 Kinked increasing | 5 | 68.7 (0.9) | 87.2 (0.9) | 64.3 (0.9) | 86.9 (0.9) | 88.5 (0.9) |
| 6 Kinked increasing | 10 | 60.3 (0.6) | 89.7 (0.7) | 57.3 (0.7) | 86.5 (0.9) | 91.0 (0.8) |
| 6 Kinked increasing | 15 | 54.9 (0.6) | 87.7 (0.8) | 54.3 (0.6) | 85.3 (0.8) | 90.4 (0.8) |
| 6 Kinked increasing | 30 | 49.4 (0.4) | 87.5 (0.7) | 47.2 (0.5) | 80.4 (0.8) | 88.2 (1.0) |
| 7 Quadratic, curved heterogeneity | 5 | 88.3 (1.0) | 88.0 (0.9) | 89.8 (0.9) | 90.6 (0.9) | 91.3 (0.8) |
| 7 Quadratic, curved heterogeneity | 10 | 90.2 (0.8) | 91.4 (0.8) | 90.3 (0.9) | 91.5 (0.8) | 92.1 (0.8) |
| 7 Quadratic, curved heterogeneity | 15 | 92.2 (0.7) | 93.3 (0.6) | 90.7 (0.8) | 92.3 (0.7) | 93.7 (0.7) |
| 7 Quadratic, curved heterogeneity | 30 | 88.9 (0.8) | 92.1 (0.7) | 86.5 (0.8) | 90.6 (0.8) | 92.4 (1.0) |

**Table S5. Data sets that could not be fitted (%), averaged over the seven scenarios.**

| Studies (k) | 3 doses, 3 knots | 3 doses, 4 knots | 5 doses, 3 knots | 5 doses, 4 knots | 5 doses, 5 knots |
|---|---|---|---|---|---|
| 5 | 0.0 | 0.1 | 0.0 | 0.2 | 5.1 |
| 10 | 0.0 | 3.1 | 0.0 | 0.6 | 15.0 |
| 15 | 0.0 | 5.3 | 0.0 | 1.1 | 22.3 |
| 30 | 0.0 | 13.4 | 0.0 | 2.4 | 44.8 |

**Table S6. Error and interval width at 15 studies.** Log relative risk units, averaged over ten doses.

| Scenario | Doses, knots | RMSE, REML (MCSE) | Median width, REML | Median width, MM | Coverage %, MM (MCSE) |
|---|---|---|---|---|---|
| 1 Linear | 3, 3 | 0.027 (0.001) | 0.094 | 0.099 | 95.1 (0.7) |
| 1 Linear | 3, 4 | 0.033 (0.001) | 0.112 | 0.267 | 98.9 (0.2) |
| 1 Linear | 5, 3 | 0.023 (0.001) | 0.083 | 0.084 | 94.5 (0.7) |
| 1 Linear | 5, 4 | 0.026 (0.001) | 0.096 | 0.108 | 96.3 (0.5) |
| 1 Linear | 5, 5 | 0.029 (0.001) | 0.107 | 0.253 | 99.0 (0.2) |
| 2 Quadratic | 3, 3 | 0.051 (0.001) | 0.145 | 0.149 | 91.4 (0.7) |
| 2 Quadratic | 3, 4 | 0.052 (0.001) | 0.158 | 0.339 | 96.9 (0.4) |
| 2 Quadratic | 5, 3 | 0.046 (0.001) | 0.136 | 0.137 | 89.0 (0.9) |
| 2 Quadratic | 5, 4 | 0.045 (0.001) | 0.146 | 0.158 | 92.9 (0.7) |
| 2 Quadratic | 5, 5 | 0.045 (0.001) | 0.153 | 0.322 | 97.5 (0.4) |
| 3 Logarithmic | 3, 3 | 0.302 (0.007) | 0.304 | 0.238 | 45.1 (0.7) |
| 3 Logarithmic | 3, 4 | 0.120 (0.003) | 0.231 | 0.480 | 86.5 (0.6) |
| 3 Logarithmic | 5, 3 | 0.252 (0.003) | 0.237 | 0.212 | 39.6 (0.6) |
| 3 Logarithmic | 5, 4 | 0.134 (0.004) | 0.212 | 0.226 | 69.8 (0.7) |
| 3 Logarithmic | 5, 5 | 0.092 (0.001) | 0.208 | 0.462 | 89.6 (0.5) |
| 4 Threshold | 3, 3 | 0.056 (0.001) | 0.146 | 0.149 | 80.0 (0.9) |
| 4 Threshold | 3, 4 | 0.051 (0.001) | 0.159 | 0.316 | 96.0 (0.5) |
| 4 Threshold | 5, 3 | 0.047 (0.001) | 0.138 | 0.137 | 77.9 (0.9) |
| 4 Threshold | 5, 4 | 0.044 (0.001) | 0.148 | 0.155 | 93.3 (0.6) |
| 4 Threshold | 5, 5 | 0.044 (0.001) | 0.154 | 0.342 | 97.2 (0.4) |
| 5 U-shaped | 3, 3 | 0.074 (0.001) | 0.149 | 0.152 | 82.7 (0.7) |
| 5 U-shaped | 3, 4 | 0.064 (0.001) | 0.164 | 0.324 | 95.4 (0.5) |
| 5 U-shaped | 5, 3 | 0.062 (0.001) | 0.137 | 0.139 | 80.2 (0.7) |
| 5 U-shaped | 5, 4 | 0.055 (0.001) | 0.147 | 0.156 | 88.2 (0.8) |
| 5 U-shaped | 5, 5 | 0.051 (0.001) | 0.154 | 0.341 | 96.5 (0.5) |
| 6 Kinked increasing | 3, 3 | 0.126 (0.002) | 0.155 | 0.158 | 54.4 (0.6) |
| 6 Kinked increasing | 3, 4 | 0.059 (0.001) | 0.162 | 0.346 | 96.1 (0.4) |
| 6 Kinked increasing | 5, 3 | 0.109 (0.001) | 0.142 | 0.142 | 54.3 (0.6) |
| 6 Kinked increasing | 5, 4 | 0.050 (0.001) | 0.145 | 0.158 | 88.0 (0.7) |
| 6 Kinked increasing | 5, 5 | 0.053 (0.001) | 0.153 | 0.340 | 96.4 (0.5) |
| 7 Quadratic, curved heterogeneity | 3, 3 | 0.058 (0.001) | 0.173 | 0.176 | 92.5 (0.6) |
| 7 Quadratic, curved heterogeneity | 3, 4 | 0.058 (0.001) | 0.188 | 0.374 | 96.8 (0.4) |
| 7 Quadratic, curved heterogeneity | 5, 3 | 0.053 (0.001) | 0.162 | 0.162 | 90.4 (0.8) |
| 7 Quadratic, curved heterogeneity | 5, 4 | 0.054 (0.001) | 0.173 | 0.183 | 92.4 (0.7) |
| 7 Quadratic, curved heterogeneity | 5, 5 | 0.054 (0.002) | 0.182 | 0.344 | 97.0 (0.5) |

## S4. One-stage and two-stage REML on the equal designs

**Table S7. Equal designs, all settings.** Coverage (%) of pointwise 95% CIs from two-stage and one-stage REML, first 100 replicates of each setting (two-stage columns on the same replicates); a dash in a coverage or difference column means fewer than 10 data sets were fitted; one-stage fitted = percentage of data sets with a converged fit; both fitted (n) = data sets fitted by both; paired difference in coverage points (Monte Carlo SE) on those data sets; mean widths on the log RR scale. A dash means no data set was fitted.

{{S_EQUAL}}

## S5. Unequal designs

**Table S8. Unequal designs, all settings.** Coverage (%) of pointwise 95% CIs, 100 replicates per setting; a dash means fewer than 10 data sets were fitted; each study has two to five non-reference doses and its own precision. Percentage fitted in parentheses where below 100.

{{T3_UNEQUAL}}

## S6. Real data: all methods

The data sets are `alcohol_crc` and `coffee_mort`, distributed with the R package dosresmeta (GPL-2) and described in its documentation, which cites Orsini et al. 2012 (alcohol; doi:10.1093/aje/kwr265) and Crippa et al. 2014 (coffee; doi:10.1093/aje/kwu194). The documentation describes the coffee data as 21 studies; the file has 22 study identifiers, some being sex-specific series from one publication. Doses shown are the grid points nearest to the stated doses.

**Table S9. Real data, three knots.**

{{REAL3}}

**Table S10. Real data, four knots.** Where a method has no row, it could not be fitted. Four knots could not be fitted to the coffee data by any method, because several studies have only two non-reference doses and the one-stage model did not converge.

{{REAL4}}

## S7. Figures from the three-knot analysis and the knot extension

![Seven small line plots, one per scenario, of the true log relative risk against dose with points showing the average REML spline estimate at 15 studies. Points lie on the line for the linear scenario and depart from it at the ends of the dose range for the logarithmic, kinked and U-shaped curves.](figures/figure1_curves.png)

**Figure S1. True curves and mean estimates.** True log relative risk against dose 0 (line) and the mean REML two-stage estimate at doses 10 to 100 over 500 replicates with 15 studies (points). Vertical scales differ between panels.

![Seven line plots, one per scenario, of coverage against number of studies for five methods. The fixed-effect line is far below 95% in all panels; random-effects lines are near 95% only for the linear curve and fall with more studies for the logarithmic, threshold and kinked curves.](figures/figure2_coverage.png)

**Figure S2. Coverage by number of studies.** Coverage of pointwise 95% intervals for five second-stage methods; the dashed line marks 95%. Data as in Table S2.

![Seven line plots, one per scenario, of REML coverage against dose for 5, 15 and 30 studies. Coverage drops sharply at low or high doses for the non-linear curves, and the drop is deeper with 30 studies.](figures/figure3_coverage_by_dose.png)

**Figure S3. Coverage by dose.** REML two-stage intervals with 5, 15 and 30 studies; the dashed line marks 95%.

![Seven line plots, one per scenario, of REML coverage against number of studies for three and four knots with three doses per study. Four knots lie well above three for the logarithmic, threshold and kinked curves but remain below 95%, far below for the logarithmic curve.](figures/figure4_knots_3doses.png)

**Figure S4. Three and four knots, three non-reference doses per study.** REML coverage with 1.96 Monte Carlo standard error bars; the dashed line marks 95%.

![Seven line plots, one per scenario, of REML coverage against number of studies for three, four and five knots with five doses per study. Coverage rises with the number of knots; with five knots all scenarios except the logarithmic curve are near or somewhat below 95%.](figures/figure5_knots_5doses.png)

**Figure S5. Three, four and five knots, five non-reference doses per study.** As Figure S4.

## S8. ADEMP checklist (Morris, White, Crowther 2019)

| Item | Reported | Where / note |
|---|---|---|
| Aims defined | yes | Introduction (one question) |
| Data-generating mechanisms | yes | Methods, Table 1; equal and unequal dose designs |
| Factors varied and combined | yes | 7 curves x k (5, 15, 30 in main text; 10 in supplement for equal designs) x knots x design, full factorial within design |
| Estimands | yes | log RR of dose x against dose 0 for the average study, x = 10 to 100 |
| Methods compared, software | yes | Methods: two-stage fixed, MM, REML, REML + Jackson-Riley (with and without floor), one-stage REML; R 4.6.0, mixmeta, dosresmeta |
| Performance measures | yes | coverage, width, bias, RMSE, Monte Carlo SE; proportion fitted |
| Number of replicates | yes | 500 (two-stage equal designs), 100 (one-stage comparison and unequal designs; 200 planned, see supplement S1) |
| Justification of number of replicates | partly | Monte Carlo SE reported (at most 1.6 points for 500, up to about 6 points for 100 replicates); no precision target set in advance |
| Monte Carlo standard errors | yes | tables and supplement |
| Seeds and generator | yes | supplement S2; Mersenne-Twister, set.seed per replicate |
| Non-convergence | yes | one-stage fitted proportion in Table 3; two-stage failures in supplement Table S5 |
| Code available | partly | supplementary files; public repository pending owner |
| Software versions | yes | supplement S2 |
| Results by scenario | yes | Tables 2-4, supplement |
| Pre-specified vs exploratory | yes | main design fixed beforehand; extensions post hoc and labelled (Methods, supplement S1) |
| Limitations | yes | Discussion |
