# Supplement: Do pointwise confidence intervals from spline dose-response meta-analysis cover the true curve? A simulation study

## S1. Pre-specification and plan

The three-knot design (seven scenarios, k = 5, 10, 15, 30, five second-stage methods, 500 replicates, seeds 20261208 + 100000 j + r for cell j and replicate r) was fixed before it was run. The knot extension (four and five knots; five non-reference doses per study; seeds 20261209 + 100000 j + r; 500 replicates) was specified in writing, with a time stamp, on 9 December 2026, after the three-knot results were known and before any four- or five-knot result existed. The one-stage comparison, the unequal designs and the real-data analysis were specified in a plan file on 10 December 2026 (hashes of the plan and of the simulation script were recorded before the runs); they are post hoc with respect to all earlier results. The plan fixed 200 replicates per cell for the one-stage and unequal designs, k = 5, 15 and 30, and a rule for reducing replicates if the run was too slow. No setting of the data generation or estimators was changed after results were seen.

**Deviations from the plan.** (1) Replicates. The rule allowed a reduction from 200 to 100 only if the run was projected to exceed 8 hours; the projection was about 5 hours, but the run was stopped for lack of computing time. A note written then stated that 100 replicates had been completed for all settings. A check of the result files on 12 December 2026 showed that replicates 1 to 50 exist for every setting with 5 or 15 studies, but that only replicates 1 to 25 exist for all settings with 30 studies (some of these also have replicates 26 to 50, 76 to 100 or 176 to 200). All tables, figures and text use replicates 1 to 50 for 5 and 15 studies and 1 to 25 for 30 studies. (2) A second pool of workers ran the same tasks in reverse order to save time. (3) Added after the runs: coverage is not tabulated when fewer than 10 data sets were fitted. The plan, hashes, scripts and result files are in the repository (to be confirmed by the owner).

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

**Table S7. Equal designs, all settings.** Coverage (%) of pointwise 95% CIs from two-stage and one-stage REML, first 50 replicates of each setting, 25 with 30 studies (two-stage columns on the same replicates); a dash in a coverage or difference column means fewer than 10 data sets were fitted; one-stage fitted = percentage of data sets with a converged fit; both fitted (n) = data sets fitted by both; paired difference in coverage points (Monte Carlo SE) on those data sets; mean widths on the log RR scale. A dash means no data set was fitted.

| Scenario | k | Design | Knots | Two-stage REML coverage | One-stage coverage | One-stage fitted (%) | Both fitted (n) | Paired difference, one minus two (MCSE) | Width two-stage | Width one-stage |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 Linear | 5 | 3 doses | 3 | 93.8 | 93.6 | 100 | 50 | -0.2 (0.2) | 0.172 | 0.172 |
| 1 Linear | 5 | 3 doses | 4 | 95.0 | 93.9 | 66 | 33 | +0.0 (0.0) | 0.207 | 0.192 |
| 1 Linear | 5 | 5 doses | 3 | 93.0 | 93.0 | 100 | 50 | +0.0 (0.0) | 0.145 | 0.145 |
| 1 Linear | 5 | 5 doses | 4 | 90.8 | 92.1 | 66 | 33 | +0.0 (0.0) | 0.173 | 0.166 |
| 1 Linear | 5 | 5 doses | 5 | 93.8 | - | 0 | 0 | - | 0.196 | - |
| 1 Linear | 15 | 3 doses | 3 | 91.8 | 91.8 | 100 | 50 | +0.0 (0.0) | 0.095 | 0.095 |
| 1 Linear | 15 | 3 doses | 4 | 93.8 | 95.7 | 56 | 24 | +0.4 (0.4) | 0.114 | 0.109 |
| 1 Linear | 15 | 5 doses | 3 | 91.6 | 91.6 | 100 | 50 | +0.0 (0.0) | 0.083 | 0.083 |
| 1 Linear | 15 | 5 doses | 4 | 91.8 | 91.7 | 82 | 41 | +0.0 (0.0) | 0.095 | 0.095 |
| 1 Linear | 15 | 5 doses | 5 | 93.9 | - | 0 | 0 | - | 0.105 | - |
| 1 Linear | 30 | 3 doses | 3 | 86.4 | 86.4 | 100 | 25 | +0.0 (0.0) | 0.067 | 0.067 |
| 1 Linear | 30 | 3 doses | 4 | 88.7 | 87.1 | 68 | 16 | +0.0 (0.0) | 0.078 | 0.078 |
| 1 Linear | 30 | 5 doses | 3 | 92.8 | 92.8 | 100 | 25 | +0.0 (0.0) | 0.060 | 0.060 |
| 1 Linear | 30 | 5 doses | 4 | 95.6 | 94.7 | 68 | 17 | +0.0 (0.0) | 0.069 | 0.069 |
| 1 Linear | 30 | 5 doses | 5 | 96.7 | - | 4 | 1 | - | 0.076 | 0.073 |
| 2 Quadratic | 5 | 3 doses | 3 | 92.0 | 92.0 | 100 | 50 | +0.0 (0.0) | 0.246 | 0.246 |
| 2 Quadratic | 5 | 3 doses | 4 | 92.2 | 88.1 | 42 | 21 | +0.0 (0.0) | 0.294 | 0.250 |
| 2 Quadratic | 5 | 5 doses | 3 | 87.6 | 87.6 | 100 | 50 | +0.0 (0.0) | 0.219 | 0.219 |
| 2 Quadratic | 5 | 5 doses | 4 | 89.6 | 85.6 | 50 | 25 | +0.0 (0.0) | 0.246 | 0.240 |
| 2 Quadratic | 5 | 5 doses | 5 | 89.8 | - | 0 | 0 | - | 0.257 | - |
| 2 Quadratic | 15 | 3 doses | 3 | 89.2 | 89.2 | 100 | 50 | +0.0 (0.0) | 0.150 | 0.150 |
| 2 Quadratic | 15 | 3 doses | 4 | 91.4 | 91.0 | 42 | 20 | +0.0 (0.0) | 0.164 | 0.161 |
| 2 Quadratic | 15 | 5 doses | 3 | 94.2 | 94.2 | 100 | 50 | +0.0 (0.0) | 0.132 | 0.132 |
| 2 Quadratic | 15 | 5 doses | 4 | 97.2 | 95.8 | 62 | 31 | -0.3 (0.3) | 0.142 | 0.138 |
| 2 Quadratic | 15 | 5 doses | 5 | 96.3 | - | 0 | 0 | - | 0.151 | - |
| 2 Quadratic | 30 | 3 doses | 3 | 87.2 | 87.2 | 100 | 25 | +0.0 (0.0) | 0.107 | 0.107 |
| 2 Quadratic | 30 | 3 doses | 4 | 95.5 | 92.1 | 56 | 11 | +0.0 (0.0) | 0.115 | 0.117 |
| 2 Quadratic | 30 | 5 doses | 3 | 88.8 | 88.8 | 100 | 25 | +0.0 (0.0) | 0.099 | 0.099 |
| 2 Quadratic | 30 | 5 doses | 4 | 94.4 | 93.3 | 48 | 12 | +0.0 (0.0) | 0.106 | 0.108 |
| 2 Quadratic | 30 | 5 doses | 5 | 96.7 | - | 0 | 0 | - | 0.110 | - |
| 3 Logarithmic | 5 | 3 doses | 3 | 63.4 | 63.4 | 100 | 50 | +0.0 (0.0) | 0.678 | 0.678 |
| 3 Logarithmic | 5 | 3 doses | 4 | 75.2 | 74.2 | 38 | 19 | +0.0 (0.0) | 0.449 | 0.369 |
| 3 Logarithmic | 5 | 5 doses | 3 | 61.0 | 61.0 | 100 | 50 | +0.0 (0.0) | 0.441 | 0.441 |
| 3 Logarithmic | 5 | 5 doses | 4 | 75.2 | 68.7 | 30 | 15 | +0.0 (0.0) | 0.405 | 0.319 |
| 3 Logarithmic | 5 | 5 doses | 5 | 81.7 | - | 0 | 0 | - | 0.405 | - |
| 3 Logarithmic | 15 | 3 doses | 3 | 51.0 | 51.0 | 100 | 50 | +0.0 (0.0) | 0.326 | 0.326 |
| 3 Logarithmic | 15 | 3 doses | 4 | 72.7 | 68.0 | 30 | 15 | +0.0 (0.0) | 0.231 | 0.233 |
| 3 Logarithmic | 15 | 5 doses | 3 | 40.4 | 40.4 | 100 | 50 | +0.0 (0.0) | 0.264 | 0.264 |
| 3 Logarithmic | 15 | 5 doses | 4 | 69.8 | 68.0 | 20 | 10 | +0.0 (0.0) | 0.219 | 0.205 |
| 3 Logarithmic | 15 | 5 doses | 5 | 80.8 | - | 0 | 0 | - | 0.210 | - |
| 3 Logarithmic | 30 | 3 doses | 3 | 37.2 | 37.2 | 100 | 25 | +0.0 (0.0) | 0.232 | 0.232 |
| 3 Logarithmic | 30 | 3 doses | 4 | 71.0 | - | 32 | 5 | - | 0.170 | 0.167 |
| 3 Logarithmic | 30 | 5 doses | 3 | 34.8 | 34.8 | 100 | 25 | +0.0 (0.0) | 0.174 | 0.174 |
| 3 Logarithmic | 30 | 5 doses | 4 | 59.2 | 59.0 | 40 | 10 | +1.0 (1.0) | 0.151 | 0.148 |
| 3 Logarithmic | 30 | 5 doses | 5 | 77.1 | - | 0 | 0 | - | 0.146 | - |
| 4 Threshold | 5 | 3 doses | 3 | 81.6 | 81.6 | 100 | 50 | +0.0 (0.0) | 0.254 | 0.254 |
| 4 Threshold | 5 | 3 doses | 4 | 86.6 | 82.7 | 44 | 22 | +0.0 (0.0) | 0.296 | 0.273 |
| 4 Threshold | 5 | 5 doses | 3 | 84.6 | 84.6 | 100 | 50 | +0.0 (0.0) | 0.239 | 0.239 |
| 4 Threshold | 5 | 5 doses | 4 | 91.8 | 88.8 | 34 | 17 | +0.0 (0.0) | 0.265 | 0.237 |
| 4 Threshold | 5 | 5 doses | 5 | 93.0 | - | 0 | 0 | - | 0.278 | - |
| 4 Threshold | 15 | 3 doses | 3 | 79.0 | 79.0 | 100 | 50 | +0.0 (0.0) | 0.141 | 0.141 |
| 4 Threshold | 15 | 3 doses | 4 | 89.8 | 88.9 | 56 | 25 | +0.0 (0.0) | 0.153 | 0.151 |
| 4 Threshold | 15 | 5 doses | 3 | 75.2 | 75.2 | 100 | 50 | +0.0 (0.0) | 0.139 | 0.139 |
| 4 Threshold | 15 | 5 doses | 4 | 89.2 | 89.3 | 54 | 26 | +0.0 (0.0) | 0.148 | 0.141 |
| 4 Threshold | 15 | 5 doses | 5 | 89.0 | - | 0 | 0 | - | 0.153 | - |
| 4 Threshold | 30 | 3 doses | 3 | 72.0 | 72.0 | 100 | 25 | +0.0 (0.0) | 0.104 | 0.104 |
| 4 Threshold | 30 | 3 doses | 4 | 90.5 | 90.7 | 60 | 13 | +0.0 (0.0) | 0.113 | 0.109 |
| 4 Threshold | 30 | 5 doses | 3 | 65.2 | 65.2 | 100 | 25 | +0.0 (0.0) | 0.095 | 0.095 |
| 4 Threshold | 30 | 5 doses | 4 | 90.8 | 83.6 | 56 | 13 | +0.0 (0.0) | 0.101 | 0.098 |
| 4 Threshold | 30 | 5 doses | 5 | 96.2 | - | 0 | 0 | - | 0.104 | - |
| 5 U-shaped | 5 | 3 doses | 3 | 88.4 | 88.4 | 100 | 50 | +0.0 (0.0) | 0.264 | 0.264 |
| 5 U-shaped | 5 | 3 doses | 4 | 90.4 | 86.3 | 48 | 24 | +0.0 (0.0) | 0.308 | 0.286 |
| 5 U-shaped | 5 | 5 doses | 3 | 85.4 | 85.4 | 100 | 50 | +0.0 (0.0) | 0.228 | 0.228 |
| 5 U-shaped | 5 | 5 doses | 4 | 90.2 | 83.5 | 46 | 23 | +0.0 (0.0) | 0.249 | 0.250 |
| 5 U-shaped | 5 | 5 doses | 5 | 92.4 | - | 0 | 0 | - | 0.266 | - |
| 5 U-shaped | 15 | 3 doses | 3 | 81.2 | 81.2 | 100 | 50 | +0.0 (0.0) | 0.143 | 0.143 |
| 5 U-shaped | 15 | 3 doses | 4 | 88.0 | 88.1 | 52 | 23 | +0.0 (0.0) | 0.157 | 0.152 |
| 5 U-shaped | 15 | 5 doses | 3 | 83.0 | 83.0 | 100 | 50 | +0.0 (0.0) | 0.134 | 0.134 |
| 5 U-shaped | 15 | 5 doses | 4 | 91.0 | 92.2 | 54 | 27 | +0.0 (0.0) | 0.146 | 0.144 |
| 5 U-shaped | 15 | 5 doses | 5 | 93.4 | - | 0 | 0 | - | 0.154 | - |
| 5 U-shaped | 30 | 3 doses | 3 | 80.4 | 80.4 | 100 | 25 | +0.0 (0.0) | 0.106 | 0.106 |
| 5 U-shaped | 30 | 3 doses | 4 | 89.5 | 90.0 | 56 | 13 | +0.0 (0.0) | 0.116 | 0.114 |
| 5 U-shaped | 30 | 5 doses | 3 | 72.0 | 72.0 | 100 | 25 | +0.0 (0.0) | 0.097 | 0.097 |
| 5 U-shaped | 30 | 5 doses | 4 | 82.5 | 81.9 | 64 | 15 | +0.0 (0.0) | 0.103 | 0.102 |
| 5 U-shaped | 30 | 5 doses | 5 | 92.0 | - | 0 | 0 | - | 0.105 | - |
| 6 Kinked increasing | 5 | 3 doses | 3 | 68.2 | 68.2 | 100 | 50 | +0.0 (0.0) | 0.262 | 0.262 |
| 6 Kinked increasing | 5 | 3 doses | 4 | 89.6 | 85.7 | 46 | 23 | +0.0 (0.0) | 0.267 | 0.255 |
| 6 Kinked increasing | 5 | 5 doses | 3 | 67.6 | 67.6 | 100 | 50 | +0.0 (0.0) | 0.260 | 0.260 |
| 6 Kinked increasing | 5 | 5 doses | 4 | 89.2 | 87.3 | 44 | 22 | +0.0 (0.0) | 0.259 | 0.241 |
| 6 Kinked increasing | 5 | 5 doses | 5 | 89.6 | - | 0 | 0 | - | 0.272 | - |
| 6 Kinked increasing | 15 | 3 doses | 3 | 53.4 | 53.4 | 100 | 50 | +0.0 (0.0) | 0.152 | 0.152 |
| 6 Kinked increasing | 15 | 3 doses | 4 | 84.9 | 84.0 | 40 | 20 | +0.0 (0.0) | 0.153 | 0.151 |
| 6 Kinked increasing | 15 | 5 doses | 3 | 54.8 | 54.8 | 100 | 50 | +0.0 (0.0) | 0.142 | 0.142 |
| 6 Kinked increasing | 15 | 5 doses | 4 | 88.8 | 91.9 | 54 | 26 | +0.0 (0.0) | 0.143 | 0.144 |
| 6 Kinked increasing | 15 | 5 doses | 5 | 93.1 | - | 0 | 0 | - | 0.150 | - |
| 6 Kinked increasing | 30 | 3 doses | 3 | 47.2 | 47.2 | 100 | 25 | +0.0 (0.0) | 0.114 | 0.114 |
| 6 Kinked increasing | 30 | 3 doses | 4 | 85.5 | 83.5 | 68 | 14 | +0.0 (0.0) | 0.111 | 0.108 |
| 6 Kinked increasing | 30 | 5 doses | 3 | 46.0 | 46.0 | 100 | 25 | +0.0 (0.0) | 0.103 | 0.103 |
| 6 Kinked increasing | 30 | 5 doses | 4 | 79.2 | 77.9 | 56 | 14 | +0.0 (0.0) | 0.103 | 0.103 |
| 6 Kinked increasing | 30 | 5 doses | 5 | 91.4 | - | 0 | 0 | - | 0.108 | - |
| 7 Quadratic, curved heterogeneity | 5 | 3 doses | 3 | 88.2 | 88.2 | 100 | 50 | +0.0 (0.0) | 0.281 | 0.280 |
| 7 Quadratic, curved heterogeneity | 5 | 3 doses | 4 | 88.2 | 80.6 | 32 | 16 | -0.6 (0.6) | 0.317 | 0.294 |
| 7 Quadratic, curved heterogeneity | 5 | 5 doses | 3 | 95.0 | 95.0 | 100 | 50 | +0.0 (0.0) | 0.283 | 0.283 |
| 7 Quadratic, curved heterogeneity | 5 | 5 doses | 4 | 95.4 | 95.4 | 48 | 24 | +0.0 (0.0) | 0.298 | 0.264 |
| 7 Quadratic, curved heterogeneity | 5 | 5 doses | 5 | 96.1 | - | 0 | 0 | - | 0.320 | - |
| 7 Quadratic, curved heterogeneity | 15 | 3 doses | 3 | 95.0 | 95.0 | 100 | 50 | +0.0 (0.0) | 0.175 | 0.175 |
| 7 Quadratic, curved heterogeneity | 15 | 3 doses | 4 | 96.4 | 98.2 | 44 | 21 | +0.0 (0.0) | 0.189 | 0.185 |
| 7 Quadratic, curved heterogeneity | 15 | 5 doses | 3 | 90.8 | 90.8 | 100 | 50 | +0.0 (0.0) | 0.163 | 0.163 |
| 7 Quadratic, curved heterogeneity | 15 | 5 doses | 4 | 92.8 | 91.4 | 44 | 22 | +0.0 (0.0) | 0.174 | 0.174 |
| 7 Quadratic, curved heterogeneity | 15 | 5 doses | 5 | 91.5 | - | 0 | 0 | - | 0.182 | - |
| 7 Quadratic, curved heterogeneity | 30 | 3 doses | 3 | 90.8 | 90.8 | 100 | 25 | +0.0 (0.0) | 0.119 | 0.119 |
| 7 Quadratic, curved heterogeneity | 30 | 3 doses | 4 | 95.2 | 96.4 | 56 | 14 | +0.0 (0.0) | 0.131 | 0.126 |
| 7 Quadratic, curved heterogeneity | 30 | 5 doses | 3 | 75.2 | 75.2 | 100 | 25 | +0.0 (0.0) | 0.111 | 0.111 |
| 7 Quadratic, curved heterogeneity | 30 | 5 doses | 4 | 82.9 | 72.5 | 48 | 12 | -0.8 (0.8) | 0.119 | 0.117 |
| 7 Quadratic, curved heterogeneity | 30 | 5 doses | 5 | 85.0 | - | 0 | 0 | - | 0.123 | - |

## S5. Unequal designs

**Table S8. Unequal designs, all settings.** Coverage (%) of pointwise 95% CIs, 50 replicates per setting, 25 with 30 studies; a dash means fewer than 10 data sets were fitted; each study has two to five non-reference doses and its own precision. Percentage fitted in parentheses where below 100.

| Scenario | k | Two-stage REML, 3 knots | Two-stage MM, 3 knots | Two-stage fixed, 3 knots | One-stage, 3 knots | One-stage, 4 knots (fitted %) | One-stage, 5 knots (fitted %) |
|---|---|---|---|---|---|---|---|
| 1 Linear | 5 | 85.8 | 90.6 | 72.0 | 84.6 | 93.6 (56) | - (0) |
| 1 Linear | 15 | 91.0 | 93.0 | 70.4 | 91.0 | 86.2 (64) | - (4) |
| 1 Linear | 30 | 91.6 | 95.6 | 63.6 | 91.6 | 92.4 (68) | - (0) |
| 2 Quadratic | 5 | 79.6 | 81.6 | 51.2 | 79.6 | 83.2 (44) | - (0) |
| 2 Quadratic | 15 | 89.4 | 87.4 | 42.8 | 89.4 | 88.3 (46) | - (0) |
| 2 Quadratic | 30 | 78.8 | 78.0 | 36.0 | 78.8 | 72.5 (48) | - (0) |
| 3 Logarithmic | 5 | 66.8 | 57.6 | 23.6 | 66.8 | 81.7 (24) | - (0) |
| 3 Logarithmic | 15 | 51.0 | 46.0 | 17.4 | 51.0 | - (18) | - (0) |
| 3 Logarithmic | 30 | 36.0 | 30.8 | 12.0 | 36.0 | - (8) | - (0) |
| 4 Threshold | 5 | 84.4 | 89.6 | 50.2 | 84.4 | 88.6 (56) | - (0) |
| 4 Threshold | 15 | 77.0 | 75.8 | 32.0 | 77.0 | 87.4 (46) | - (0) |
| 4 Threshold | 30 | 70.8 | 71.6 | 25.2 | 70.8 | 88.2 (44) | - (0) |
| 5 U-shaped | 5 | 73.8 | 75.0 | 43.8 | 73.8 | 80.0 (50) | - (0) |
| 5 U-shaped | 15 | 79.8 | 78.0 | 34.8 | 79.8 | 84.1 (44) | - (0) |
| 5 U-shaped | 30 | 77.6 | 77.2 | 32.0 | 77.6 | 88.2 (44) | - (0) |
| 6 Kinked increasing | 5 | 68.6 | 69.0 | 32.0 | 68.2 | 87.5 (48) | - (0) |
| 6 Kinked increasing | 15 | 57.0 | 57.0 | 23.6 | 57.0 | 92.9 (42) | - (0) |
| 6 Kinked increasing | 30 | 51.2 | 48.4 | 19.2 | 51.2 | 94.5 (44) | - (0) |
| 7 Quadratic, curved heterogeneity | 5 | 83.6 | 87.2 | 34.8 | 83.6 | 75.8 (24) | - (0) |
| 7 Quadratic, curved heterogeneity | 15 | 91.6 | 91.2 | 36.2 | 91.6 | 93.0 (40) | - (0) |
| 7 Quadratic, curved heterogeneity | 30 | 87.2 | 86.8 | 38.0 | 87.2 | 87.7 (52) | - (0) |

## S6. Real data: all methods

The data sets are `alcohol_crc` and `coffee_mort`, distributed with the R package dosresmeta (GPL-2) and described in its documentation, which cites Orsini et al. 2012 (alcohol; doi:10.1093/aje/kwr265) and Crippa et al. 2014 (coffee; doi:10.1093/aje/kwu194). The documentation describes the coffee data as 21 studies; the file has 22 study identifiers, some being sex-specific series from one publication. Doses shown are the grid points nearest to the stated doses.

**Table S9. Real data, three knots.**

Alcohol (g/day) and colorectal cancer, 3 knots. Relative risk against dose 0 (95% CI); width ratio = CI width on the log scale divided by that of two-stage REML.

| Method | Dose 15 | Dose 30 | Dose 45 | Dose 60 | Width ratio (mean over the four doses) |
|---|---|---|---|---|---|
| Fixed effect | 1.01 (0.93-1.11) | 1.12 (1.00-1.24) | 1.33 (1.18-1.50) | 1.61 (1.35-1.92) | 0.92 |
| MM | 1.00 (0.90-1.11) | 1.10 (0.97-1.25) | 1.32 (1.16-1.49) | 1.61 (1.35-1.93) | 1.01 |
| REML two-stage | 1.00 (0.90-1.11) | 1.10 (0.97-1.25) | 1.32 (1.17-1.49) | 1.62 (1.35-1.93) | 1.00 |
| REML + JR | 1.00 (0.90-1.11) | 1.10 (0.97-1.25) | 1.32 (1.16-1.50) | 1.62 (1.35-1.94) | 1.01 |
| REML + JR floored | 1.00 (0.89-1.12) | 1.10 (0.96-1.26) | 1.32 (1.15-1.51) | 1.62 (1.33-1.97) | 1.09 |
| REML one-stage | 1.00 (0.90-1.11) | 1.10 (0.97-1.25) | 1.32 (1.17-1.49) | 1.62 (1.35-1.93) | 1.00 |

Coffee (cups/day) and all-cause mortality, 3 knots. Relative risk against dose 0 (95% CI); width ratio = CI width on the log scale divided by that of two-stage REML.

| Method | Dose 2 | Dose 4 | Dose 6 | Dose 9 | Width ratio (mean over the four doses) |
|---|---|---|---|---|---|
| Fixed effect | 0.89 (0.88-0.90) | 0.85 (0.83-0.86) | 0.86 (0.84-0.88) | 0.89 (0.85-0.93) | 0.47 |
| MM | 0.88 (0.85-0.91) | 0.84 (0.82-0.86) | 0.86 (0.84-0.88) | 0.92 (0.84-1.00) | 0.77 |
| REML two-stage | 0.87 (0.84-0.90) | 0.83 (0.79-0.86) | 0.84 (0.80-0.88) | 0.89 (0.81-0.97) | 1.00 |
| REML + JR | 0.87 (0.83-0.91) | 0.83 (0.78-0.87) | 0.84 (0.80-0.89) | 0.89 (0.80-0.98) | 1.17 |
| REML + JR floored | 0.87 (0.83-0.91) | 0.83 (0.78-0.87) | 0.84 (0.80-0.89) | 0.89 (0.80-0.98) | 1.17 |
| REML one-stage | 0.87 (0.85-0.90) | 0.82 (0.79-0.86) | 0.83 (0.79-0.87) | 0.87 (0.81-0.92) | 0.88 |

**Table S10. Real data, four knots.** Where a method has no row, it could not be fitted. Four knots could not be fitted to the coffee data by any method, because several studies have only two non-reference doses and the one-stage model did not converge.

Alcohol (g/day) and colorectal cancer, 4 knots. Relative risk against dose 0 (95% CI); width ratio = CI width on the log scale divided by that of two-stage REML.

| Method | Dose 15 | Dose 30 | Dose 45 | Dose 60 | Width ratio (mean over the four doses) |
|---|---|---|---|---|---|
| Fixed effect | 0.99 (0.89-1.09) | 1.15 (1.02-1.30) | 1.34 (1.19-1.52) | 1.53 (1.26-1.87) | 0.93 |
| MM | 0.97 (0.85-1.10) | 1.14 (0.99-1.31) | 1.33 (1.17-1.51) | 1.53 (1.25-1.86) | 1.03 |
| REML two-stage | 0.97 (0.86-1.10) | 1.14 (1.00-1.30) | 1.33 (1.18-1.51) | 1.53 (1.25-1.86) | 1.00 |
| REML + JR | 0.97 (0.86-1.09) | 1.14 (1.00-1.29) | 1.33 (1.18-1.50) | 1.53 (1.26-1.85) | 0.96 |
| REML + JR floored | 0.97 (0.85-1.10) | 1.14 (0.99-1.31) | 1.33 (1.17-1.52) | 1.53 (1.24-1.89) | 1.06 |
| REML one-stage | 0.97 (0.86-1.10) | 1.14 (1.00-1.30) | 1.33 (1.18-1.51) | 1.53 (1.25-1.86) | 1.00 |

Coffee (cups/day) and all-cause mortality, 4 knots. Relative risk against dose 0 (95% CI); width ratio = CI width on the log scale divided by that of two-stage REML.

| Method | Dose 2 | Dose 4 | Dose 6 | Dose 9 | Width ratio (mean over the four doses) |
|---|---|---|---|---|---|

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
| Number of replicates | yes | 500 (two-stage equal designs), 50, or 25 with 30 studies (one-stage comparison and unequal designs; 200 planned, see supplement S1) |
| Justification of number of replicates | partly | Monte Carlo SE reported (at most 1.6 points for 500, up to about 10 points for 25 to 50 replicates); no precision target set in advance |
| Monte Carlo standard errors | yes | tables and supplement |
| Seeds and generator | yes | supplement S2; Mersenne-Twister, set.seed per replicate |
| Non-convergence | yes | one-stage fitted proportion in Table 3; two-stage failures in supplement Table S5 |
| Code available | partly | supplementary files; public repository pending owner |
| Software versions | yes | supplement S2 |
| Results by scenario | yes | Tables 2-4, supplement |
| Pre-specified vs exploratory | yes | main design fixed beforehand; extensions post hoc and labelled (Methods, supplement S1) |
| Limitations | yes | Discussion |
