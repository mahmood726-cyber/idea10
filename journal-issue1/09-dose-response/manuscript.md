# Do pointwise confidence intervals from spline dose-response meta-analysis cover the true curve? A simulation study

[OWNER TO CONFIRM: author names and order]

[OWNER TO CONFIRM: affiliations, ORCID iD(s), corresponding author]

## Abstract

**Background:** Meta-analyses of how risk changes with dose often draw a smooth curve (a spline) with a 95% confidence interval (CI). Knots set where the curve may bend. How often these intervals contain the true curve is little studied.

**Methods:** We simulated seven known true curves, 5 to 30 studies and equal or unequal numbers of doses. We compared pooling in two stages (each study first) or in one model, with three to five knots. Coverage is the percentage of intervals containing the truth; a good 95% interval scores about 95%. Analyses beyond the three-knot design were added after earlier results were known. Two real data sets were also analysed.

**Results:** With three knots placed at percentiles of all doses, random-effects (restricted maximum likelihood) coverage was 93 to 94% for a straight-line truth but 36 to 66% for a logarithmic one. Fixed knots at doses 0, 10 and 50 gave 72 to 77% for the logarithmic curve but lowered coverage for the other non-linear curves. With three doses per study, four knots raised coverage for the threshold, U-shaped and kinked curves to 87 to 91%, but only to 69 to 76% for the logarithmic curve. With five knots and 30 studies, 45% of data sets could not be fitted even with five doses per study. The one-stage model agreed closely when it converged, but did so in 25 to 75% of data sets with four knots and at most 1% with five. With 5 studies, unequal designs lowered three-knot coverage by 0.3 to 8.1 points; with 15 or 30 studies no clear difference was seen. In two real data sets, intervals ignoring between-study differences were 0.47 and 0.90 times as wide as random-effects intervals.

**Conclusions:** In these simulations, coverage depended strongly on knot position. Three knots gave close to 95% for the linear curve in all three placements; no placement did so for all curves, and none was best for every curve. More knots helped but needed enough doses in every study. Authors should report knot positions and show how the curve and interval change with them.

**Keywords:** Meta-Analysis as Topic; Computer Simulation; Dose-Response Relationship, Drug; Models, Statistical; Confidence Intervals; restricted cubic splines

**Abbreviations:** ADEMP, aims, data-generating mechanisms, estimands, methods, performance measures; CI, confidence interval; JR, Jackson-Riley; k, number of studies; MCSE, Monte Carlo standard error; MM, method of moments; REML, restricted maximum likelihood; RR, relative risk.

## Introduction

Meta-analyses of exposures such as alcohol, coffee or body weight usually pool dose-response curves rather than single contrasts. Each study reports a relative risk at several exposure levels against a common reference group. Greenland and Longnecker showed how to account for the correlation induced by the shared reference [1], and the approach has been extended to non-linear curves [2,3]. In the common two-stage analysis a curve is fitted within each study, usually with a restricted cubic spline [4,5], and the coefficients are pooled by multivariate meta-analysis [6,7]; a one-stage alternative fits one mixed model to all the data [8]. Authors then draw the pooled curve with a pointwise 95% confidence interval (CI) and read it as a statement about the true curve.

Whether that statement is justified has had little study. A simulation study of Bayesian and one-stage frequentist spline models reported coverage of the spline coefficients, and found that for some true curves the estimates were biased when knots were placed at percentiles of dose and not where the curve changed [9]. We do not know of a study that reports how often pointwise intervals contain the true curve, as a function of the second-stage method, the number of knots, a one-stage or two-stage fit, and the dose design of the studies. The question in this paper is therefore: **how often does a pointwise 95% CI from a spline dose-response meta-analysis contain the true curve, and do more knots or a one-stage model improve that?** We also show how much the intervals differ between methods in two open real data sets, where the truth is unknown.

## Methods

The study is reported following the ADEMP structure [10]; the completed checklist is in the supplement. The main three-knot design was fixed before it was run. The extension to four and five knots, the one-stage comparison, the unequal designs, the real-data analysis and the comparison of knot positions were specified after earlier results were known and are therefore post hoc (supplement S1).

**Data-generating mechanism.** Each study had a reference group at dose 0 and a number of non-reference doses drawn uniformly between a study-specific lower limit (uniform on 0 to 20) and upper limit (uniform on 80 to 100). Arm-level errors were independent and normal with standard error 0.05(1 + 0.1x/100) at dose x, and the reference arm was shared, so that the log RRs within a study were correlated. The observed log RR at dose x was the true curve against dose 0, plus a study-specific deviation b1(x/100) (scenario 7 added b2(x/100)^2), plus arm error. That is, y(x) = f(x) - f(0) + b1(x/100) + u(x) - u(0), where u(x) is the error of the arm at dose x. Seven true curves were used (Table 1), with 5, 10, 15 or 30 studies (10 only in the two-stage equal designs, reported in the supplement) and 500 replicates per setting for the two-stage analyses of the equal designs. The one-stage and unequal-design analyses used 100 replicates per setting instead of the planned 200. The first 25 or 50 had been analysed before the remaining replicates were run, with no change to settings or seeds (supplement S1). Two kinds of design were used. In equal designs every study had three, or every study five, non-reference doses and the same precision. In unequal designs each study had two to five non-reference doses (equally likely) and its standard errors were multiplied by exp(0.5z), z standard normal.

**Estimand.** The log RR of dose x against dose 0 for the average study, at x = 10, 20, ..., 100.

**Analyses.** A natural cubic spline centred at dose 0 was used, with knots at percentiles of all doses in the data set: 10th, 50th and 90th for three knots; 5th, 35th, 65th and 95th for four; 5th, 27.5th, 50th, 72.5th and 95th for five [4]. Percentiles were taken over all doses, including each study's reference dose 0, so the lowest knot was at dose 0; with 15 studies and three non-reference doses the three knots lay on average near doses 0, 37 and 78. In a post hoc analysis we repeated the two-stage REML analysis with three knots (equal designs, three non-reference doses, same data) with two other placements: the 10th, 50th and 90th percentiles of the non-reference doses only, and fixed knots at doses 0, 10 and 50. The two-stage analysis estimated each study's coefficients by generalised least squares with the shared-reference covariance and pooled them with a fixed-effect model, the matrix method of moments (MM) [11], or restricted maximum likelihood (REML) with unstructured between-study covariance, using the R package mixmeta [7]. For REML we also computed the Jackson-Riley (JR) correction [12], which scales the covariance of the pooled coefficients by the weighted residual sum of squares divided by its degrees of freedom and uses a t distribution, with and without a floor of 1 on the scale factor [13]. The JR code is ours; its one-coefficient case equals the Hartung-Knapp-Sidik-Jonkman method in metafor [14] to 1e-15, but the multivariate case was not compared with independent software. The one-stage analysis used dosresmeta [3,8] with REML and an unstructured between-study covariance matrix, on the same data and knots. All intervals are pointwise and normal-theory except JR. A data set was counted as not fitted for a method if any step failed or, for the one-stage analysis, the optimiser reported non-convergence after 500 iterations; such data sets were excluded for that method and the proportion fitted is reported. An AI system (Claude, Anthropic; [OWNER TO CONFIRM: model version]) wrote and ran the analysis code under the authors' direction. R 4.6.0 was used with mixmeta 1.2.2 and dosresmeta 2.2.0. In tables and Figure 1, coverage is not shown when fewer than 10 data sets were fitted (a rule added after the runs).

**Performance.** Coverage of the 95% CI (proportion containing the true value, averaged over the ten doses), mean width, bias and root mean squared error, each with a Monte Carlo standard error (MCSE). Bias is the mean of estimate minus truth and root mean squared error the square root of the mean squared difference; the MCSE of coverage is computed across data sets. With 500 replicates the standard error of a coverage near 95% is about 1 point. Paired comparisons use data sets fitted by both methods. Seeds and software versions are given in the supplement; code is provided as supplementary files.

**Real data.** Two open data sets shipped with dosresmeta [3] were analysed: alcohol and colorectal cancer (8 studies, incidence-rate data) and coffee and all-cause mortality (22 series from 15 publications, some split by sex, with 2 to 5 non-reference doses each). The data come from published meta-analyses [2,15]. Three knots (and four, where possible) were placed as above; all methods were fitted. Without a known truth these examples show agreement between methods, not accuracy.

**Table 1. True curves.** Log relative risk f(x) against dose 0 for dose x from 0 to 100. SD, standard deviation of the study-specific random coefficient b1 (b2 for scenario 7).

| Scenario | True curve f(x) | SD of b1 | SD of b2 |
|---|---|---|---|
| 1 Linear | 0.01x | 0.10 | 0 |
| 2 Quadratic | 0.01x - 0.0001x^2 | 0.22 | 0 |
| 3 Logarithmic | 0.3 ln(x + 1) | 0.316 | 0 |
| 4 Threshold | 0.01 max(x - 50, 0) | 0.22 | 0 |
| 5 U-shaped | 0.0002[(x - 50)^2 - 2500] | 0.22 | 0 |
| 6 Kinked increasing | -0.01(20 - x) + 0.2 if x < 20, else 0.0002(x - 20)^2 + 0.2 | 0.22 | 0 |
| 7 Quadratic, curved heterogeneity | 0.01x - 0.0001x^2 | 0.22 | 0.22 |

## Results

### Three knots, equal designs

Intervals that ignored between-study variation (fixed effect) covered the true curve 15.9 to 86.1% of the time (Table 2). With a linear true curve, which a three-knot spline can represent, REML intervals covered 93.1 to 94.2% at every number of studies. For the logarithmic, threshold, U-shaped and kinked curves coverage was lower and fell as studies were added, as the intervals narrowed around a biased curve: for the logarithmic curve REML coverage was 66.4% with 5 studies and 36.4% with 30, and for the kinked curve 68.7% and 49.4%. For the two quadratic scenarios it was 87.8 to 92.2%. Compared with REML, the Jackson-Riley correction changed coverage by −1 to +11 points and the method of moments by −7 to +2 points; neither restored nominal coverage for the logarithmic, threshold, U-shaped or kinked curves (supplement Table S2). Coverage averaged over doses hides large local failures: with 15 studies the REML intervals for the kinked curve covered 1.0% of the time at dose 10 and 6.6% at dose 100, but 92.2% at dose 40 (supplement Figure S3).

**Table 2. Coverage (%) of pointwise 95% CIs, averaged over ten doses.** Equal designs, 500 replicates per entry; MCSE at most 1.6 points. Three knots unless stated; 3 or 5 doses are non-reference doses per study; the three-knot columns use three.

| Scenario | Fixed effect, 3 knots, k = 15 | REML, 3 knots, k = 5 | REML, 3 knots, k = 15 | REML, 3 knots, k = 30 | REML, 4 knots, 3 doses, k = 15 | REML, 5 knots, 5 doses, k = 15 |
|---|---|---|---|---|---|---|
| 1 Linear | 85.5 | 93.1 | 94.2 | 94.0 | 94.0 | 94.6 |
| 2 Quadratic | 63.0 | 87.8 | 90.5 | 88.4 | 92.0 | 94.1 |
| 3 Logarithmic | 21.6 | 66.4 | 49.8 | 36.4 | 75.8 | 78.5 |
| 4 Threshold | 47.4 | 86.0 | 78.7 | 68.9 | 91.4 | 93.3 |
| 5 U-shaped | 53.3 | 84.8 | 81.8 | 76.9 | 88.5 | 91.5 |
| 6 Kinked increasing | 31.7 | 68.7 | 54.9 | 49.4 | 87.7 | 90.4 |
| 7 Quadratic, curved heterogeneity | 56.8 | 88.3 | 92.2 | 88.9 | 93.3 | 93.7 |

### More knots

With three non-reference doses per study, four knots raised REML coverage (Table 2) for the threshold, U-shaped and kinked curves to 87 to 91% at all numbers of studies, but only to 69 to 76% for the logarithmic curve. With five doses per study and five knots, REML coverage was 88 to 95% for all curves except the logarithmic one (75 to 81%). The logarithmic curve bends most sharply near zero; at dose 10 fewer than 2% of intervals contained the truth with three, four or five knots at 15 studies. Where three knots were adequate, extra knots only cost precision (RMSE at 15 studies with a linear curve 0.027 with three knots and 0.033 with four; supplement Table S6).

The price was fits that could not be made (Table 3). In two stages every study must supply at least as many non-reference doses as spline coefficients, and a study whose doses lie on one side of an interior knot cannot identify them. Five knots cannot be fitted in two stages to studies with three non-reference doses at all; with five doses, 45% of data sets at 30 studies could not be fitted. With four knots and three doses, 13% could not be fitted at 30 studies (supplement Table S5). Fitted did not mean well identified: in the cells checked, 89 to 93% of fitted data sets with four knots and three doses, or five knots and five doses, contained a study with a first-stage standard error above 10 log RR units (supplement S2), and, where the within-study fit was saturated, the median width of method-of-moments intervals was 1.9 to 2.4 times that of REML at 15 studies (supplement Table S6).

**Table 3. Data sets fitted (%), two-stage and one-stage REML.** Equal designs, 15 studies, first 100 replicates of each setting. The one-stage model was fitted by dosresmeta with unstructured between-study covariance.

| Scenario | 3 doses, 4 knots: two-stage | 3 doses, 4 knots: one-stage | 5 doses, 4 knots: two-stage | 5 doses, 4 knots: one-stage | 5 doses, 5 knots: two-stage | 5 doses, 5 knots: one-stage |
|---|---|---|---|---|---|---|
| 1 Linear | 90 | 59 | 99 | 75 | 73 | 0 |
| 2 Quadratic | 98 | 47 | 99 | 65 | 73 | 0 |
| 3 Logarithmic | 94 | 26 | 100 | 25 | 79 | 0 |
| 4 Threshold | 92 | 51 | 98 | 52 | 78 | 0 |
| 5 U-shaped | 95 | 54 | 97 | 51 | 80 | 0 |
| 6 Kinked increasing | 97 | 49 | 99 | 53 | 86 | 0 |
| 7 Quadratic, curved heterogeneity | 95 | 47 | 100 | 52 | 78 | 0 |

### One-stage analysis

When the one-stage model converged, its results were almost always the same as those of two-stage REML. Over 6,186 data sets fitted by both, the setting means of coverage differed by at most 0.6 point; in single data sets coverage differed in 0.3% of them and mean interval width differed by more than 1% in 0.7%. With three knots the one-stage model always converged. With four knots it converged in 25 to 75% (mean 49%) of data sets, and with five knots in 0 to 1% (Table 3, Figure 1), less often than the two-stage fit. We did not try a structured between-study covariance or another optimiser, so we cannot say whether a one-stage model can get round the identification limit. In the equal designs, the default unstructured model did not.

![Four small plots of coverage against number of studies for three and five knots, two-stage and one-stage, for the linear, logarithmic, threshold and kinked curves with five doses per study. Two-stage five-knot coverage is about 88 to 95% except for the logarithmic curve; one-stage three-knot lines lie close to the two-stage lines, and there is no one-stage five-knot line because it rarely converged.](figures/figure_r3_coverage.png)

**Figure 1. Coverage by number of studies, five doses per study.** Two-stage and one-stage REML with three and five knots, first 100 replicates; bars are 1.96 MCSE; dotted line at 95%. Missing points: fewer than 10 data sets fitted.

### Unequal designs

When studies had two to five non-reference doses and different precision, three-knot REML coverage for the linear curve was 88.1 to 93.6% across numbers of studies, against 93.1 to 94.2% with equal designs. Compared with the equal three-dose design (500 replicates), unequal-design coverage with 5 studies was lower for all seven curves, by 0.3 to 8.1 points, and by more than two standard errors of the difference for three of them. With 15 or 30 studies, none of 14 settings differed by more than two standard errors (differences from −3 to +2 points), so a consistent further loss was not shown there, although with 100 replicates a loss of a few points could be missed. The two designs differ in both number of doses and precision, so these runs do not show which is responsible. Paired on the same data sets, the floored Jackson-Riley correction covered more often than REML by more than two standard errors in 21 of 21 settings (by up to 8 points); the method of moments showed no consistent difference. Studies with only two non-reference doses prevented any fit with more than three knots in two stages, and the one-stage model with four knots converged in 16 to 65% (mean 44%) of data sets. Its coverage on those data sets (Table 4) is not directly comparable with the other columns, which use all data sets.

**Table 4. Coverage (%) of pointwise 95% CIs in unequal designs.** Each study has two to five non-reference doses and its own precision; 15 studies, 100 replicates per entry (MCSE up to about 6 points). A dash means fewer than 10 data sets were fitted. Three knots in the two-stage analyses; the one-stage column has four knots, with the percentage of data sets fitted in parentheses.

| Scenario | Fixed effect | MM | REML | REML + JR floored | One-stage, 4 knots (fitted %) |
|---|---|---|---|---|---|
| 1 Linear | 70.0 | 93.1 | 91.2 | 92.3 | 88.3 (64) |
| 2 Quadratic | 44.2 | 88.9 | 90.3 | 91.6 | 88.3 (46) |
| 3 Logarithmic | 15.6 | 44.1 | 50.4 | 58.0 | 64.1 (17) |
| 4 Threshold | 33.4 | 78.4 | 78.1 | 81.1 | 90.4 (48) |
| 5 U-shaped | 39.4 | 81.7 | 82.1 | 84.7 | 86.8 (47) |
| 6 Kinked increasing | 22.7 | 56.0 | 56.3 | 59.0 | 88.2 (45) |
| 7 Quadratic, curved heterogeneity | 37.6 | 91.6 | 92.2 | 93.2 | 94.0 (42) |

### Knot positions (post hoc)

Where the three knots were put changed coverage greatly (Table 5). For the linear curve it stayed between 92.6 and 94.3% in all three positions. For the logarithmic curve, fixed knots at 0, 10 and 50 raised coverage from 36 to 66% to 72 to 77%, still short of 95%, whereas percentiles of the non-reference doses lowered it to 29 to 62%. The same fixed knots lowered coverage for the other non-linear curves, for example from 69 to 86% to 48 to 80% for the threshold curve. Percentiles of the non-reference doses helped the threshold and kinked curves but not the U-shaped or quadratic curves. With that placement, which has no knot at dose 0, a few data sets could not be fitted (at least 460 of 500 were fitted in every setting).

**Table 5. Coverage (%) of two-stage REML intervals with three knots in three positions.** Equal designs, three non-reference doses, 500 replicates per entry. "All doses" is the placement used elsewhere in this paper; "non-reference" uses the same percentiles of the non-reference doses only; "fixed" puts knots at doses 0, 10 and 50. Monte Carlo standard error at most 1.1 points; data sets that could not be fitted are excluded (at least 460 of 500 fitted).

| Scenario | All doses, k = 5 | All doses, k = 15 | All doses, k = 30 | Non-reference, k = 5 | Non-reference, k = 15 | Non-reference, k = 30 | Fixed, k = 5 | Fixed, k = 15 | Fixed, k = 30 |
|---|---|---|---|---|---|---|---|---|---|
| 1 Linear | 93 | 94 | 94 | 93 | 94 | 94 | 94 | 94 | 94 |
| 2 Quadratic | 88 | 90 | 88 | 81 | 80 | 76 | 84 | 74 | 63 |
| 3 Logarithmic | 66 | 50 | 36 | 62 | 43 | 29 | 76 | 77 | 72 |
| 4 Threshold | 86 | 79 | 69 | 88 | 89 | 88 | 80 | 64 | 48 |
| 5 U-shaped | 85 | 82 | 77 | 73 | 69 | 68 | 73 | 53 | 42 |
| 6 Kinked increasing | 69 | 55 | 49 | 73 | 62 | 59 | 66 | 48 | 40 |
| 7 Quadratic, curved heterogeneity | 88 | 92 | 89 | 83 | 82 | 76 | 84 | 78 | 66 |

### Real data

We fitted the two open data sets: alcohol and colorectal cancer (8 studies, 5 non-reference doses each) and coffee and all-cause mortality (22 series; Figure 2, supplement Tables S9 and S10). Widths below are ratios to the two-stage REML interval width, averaged over the plotted dose range. In the alcohol data the Jackson-Riley variance scale factor was 0.86, below 1; all methods gave practically the same curve, fixed-effect intervals were 0.90 times as wide, and floored Jackson-Riley intervals were 9% wider. In the coffee data heterogeneity was larger (factor 1.30): fixed-effect intervals were 0.47 times as wide, method-of-moments intervals 0.79 times, Jackson-Riley intervals 1.17 times, and one-stage intervals 0.87 times (0.67 to 1.05 across doses). Pooled log RRs differed from those of two-stage REML by at most 0.03. Four knots could be fitted to the alcohol data: the curve stayed within 0.06 log RR of the three-knot curve, but intervals were 19% wider on average and up to 2.0 times as wide at some doses. Four knots could not be fitted to the coffee data, where two-stage fitting is impossible because some series have only two non-reference doses and the one-stage model did not converge.

![Two panels showing relative risk against dose with 95% intervals for four methods. In the alcohol data the four methods nearly coincide. In the coffee data the fixed-effect interval is much narrower than the others.](figures/figure_r3_real.png)

**Figure 2. Real data, three knots.** Relative risk against dose 0 with 95% CIs (dashed) from a fixed-effect model, two-stage REML, one-stage REML and floored Jackson-Riley REML.

## Discussion

In these simulations the pointwise interval of a three-knot spline meta-analysis was close to 95% only when the true curve was a straight line. Elsewhere it depended strongly on knot position: moving three knots changed coverage for some curves by tens of points, and no position tried was best for every curve (Table 5). With knots at percentiles of all doses, coverage for the logarithmic, threshold, U-shaped and kinked curves was below 95%, often far below, fell as more studies were added, and was not repaired by changing the second-stage method. Four or five knots recovered much of the loss, except for the logarithmic curve, but only in data sets where every study had enough doses to fit them. A one-stage model with unstructured between-study covariance converged in only about half of four-knot fits and almost never with five knots. The unequal designs showed the same pattern by curve; coverage was somewhat lower with 5 studies, with no clear difference with 15 or 30. In the two real data sets, the fixed-effect interval was about half as wide as the REML interval in the heterogeneous example and 0.90 times as wide in the homogeneous one; the random-effects methods differed less. That knot placement matters for some shapes agrees with an earlier simulation [9].

For practice, a pointwise interval from a spline meta-analysis reflects sampling uncertainty and between-study variation under the chosen spline; it does not allow for a spline that cannot take the shape of the true curve. Authors should show the observed dose range, report the knot positions and how the curve and interval change with their number and position [4,5,9], and avoid reading narrow intervals at the extremes of the dose range as evidence. These simulations do not tell an analyst how many knots to use in a given data set, and we did not test whether a data-based choice of knots keeps the coverage levels reported here.

### Limitations

- *Replicates and deviation.* The one-stage and unequal-design analyses have 100 replicates per setting, not the 200 planned. Monte Carlo standard errors are up to about 6 points, so differences of a few points cannot be interpreted. Fitted proportions near 50% have standard errors of about 5 points.
- *One-stage models.* Only an unstructured between-study covariance and the default optimiser were used. A diagonal or low-rank covariance, or another optimiser, might converge more often.
- *Design.* Seven curves, one heterogeneity pattern per curve, normal errors with known standard errors on the log RR scale, doses uniform over most of the range, and no category-midpoint error, publication bias or confounding. The size of heterogeneity differs between curves, so shape is not the only difference between scenarios. The unequal designs change the number of doses and the precision together.
- *Knots.* Four and five knots were studied at one placement each. Three placements of three knots were compared, after the other results were known and only for two-stage REML with three non-reference doses; the fixed placement was chosen knowing that the logarithmic curve changes most at low doses. Data-based knot choice and fractional polynomials [16] were not studied.
- *Unfitted data sets.* Results for four and five knots describe data sets that could be fitted; an analyst might instead drop studies or change method. Three-knot coverage on the retained data sets differed from that on all data sets by less than 1 point (supplement S3).
- *Pre-specification.* Only the three-knot design was fixed before its results were seen, and it was not registered. The other parts were specified after earlier results were known. Plans are dated files; there is no version-control record.
- *Software.* The Jackson-Riley code is ours and was checked against independent software only for one coefficient. REML can have local maxima that the software reports as converged (supplement S2).
- *Real data.* Two examples with no known truth; they show agreement between methods, not accuracy.
- *Pointwise coverage.* Simultaneous coverage of the whole curve was not assessed.

## Statements

**Author contributions (CRediT):** [OWNER TO CONFIRM: for each author, e.g. Conceptualization, Methodology, Software, Formal analysis, Writing - original draft, Writing - review and editing]

**Funding:** [OWNER TO CONFIRM: no funding statement is available]

**Competing interests:** [OWNER TO CONFIRM: author names] One author is an editor of the journal to which this manuscript is submitted. That author has no role in the editorial handling of or decision on this manuscript, which is handled by an editor independent of the authors. [OWNER TO CONFIRM: any other competing interests.]

**Ethics:** Not applicable: computer-generated data and two published, openly distributed aggregate data sets; no human participants were recruited. [OWNER TO CONFIRM]

**Data availability:** The simulations generate all data from the stated seeds. Per-replicate results, summary files, the real-data input (distributed with the R package dosresmeta) and the analysis scripts are supplementary files. [OWNER TO CONFIRM: public repository, licence and DOI]

**Code availability:** All scripts for simulation, tables and figures are provided as supplementary files. [OWNER TO CONFIRM: repository URL and licence]

**Use of artificial intelligence:** An AI system (Claude, Anthropic; [OWNER TO CONFIRM: model version]) wrote and ran the analysis code, including the independent re-implementation and checks in supplement S2, and drafted and edited manuscript text. [OWNER TO CONFIRM: that the authors reviewed the code, results and text.] The authors are responsible for the content. The AI system is not an author.

## References

1. Greenland S, Longnecker MP. Methods for Trend Estimation from Summarized Dose-Response Data, with Applications to Meta-Analysis. American Journal of Epidemiology. 1992;135(11):1301-1309. doi:10.1093/oxfordjournals.aje.a116237. PMID: 1626547.
2. Orsini N, Li R, Wolk A, Khudyakov P, Spiegelman D. Meta-Analysis for Linear and Nonlinear Dose-Response Relations: Examples, an Evaluation of Approximations, and Software. American Journal of Epidemiology. 2012;175(1):66-73. doi:10.1093/aje/kwr265. PMID: 22135359.
3. Crippa A, Orsini N. Multivariate Dose-Response Meta-Analysis: The dosresmeta R Package. Journal of Statistical Software. 2016;72(Code Snippet 1). doi:10.18637/jss.v072.c01.
4. Harrell FE Jr. Regression Modeling Strategies. 2nd ed. Cham: Springer. 2015. doi:10.1007/978-3-319-19425-7.
5. Desquilbet L, Mariotti F. Dose-response analyses using restricted cubic spline functions in public health research. Statistics in Medicine. 2010;29(9):1037-1057. doi:10.1002/sim.3841. PMID: 20087875.
6. Gasparrini A, Armstrong B, Kenward MG. Multivariate meta-analysis for non-linear and other multi-parameter associations. Statistics in Medicine. 2012;31(29):3821-3839. doi:10.1002/sim.5471. PMID: 22807043.
7. Sera F, Armstrong B, Blangiardo M, Gasparrini A. An extended mixed-effects framework for meta-analysis. Statistics in Medicine. 2019;38(29):5429-5444. doi:10.1002/sim.8362. PMID: 31647135.
8. Crippa A, Discacciati A, Bottai M, Spiegelman D, Orsini N. One-stage dose–response meta-analysis for aggregated data. Statistical Methods in Medical Research. 2019;28(5):1579-1596. doi:10.1177/0962280218773122. PMID: 29742975.
9. Hamza T, Cipriani A, Furukawa TA, Egger M, Orsini N, Salanti G. A Bayesian dose-response meta-analysis model: A simulations study and application. Statistical Methods in Medical Research. 2021;30(5):1358-1372. doi:10.1177/0962280220982643. PMID: 33504274.
10. Morris TP, White IR, Crowther MJ. Using simulation studies to evaluate statistical methods. Statistics in Medicine. 2019;38(11):2074-2102. doi:10.1002/sim.8086. PMID: 30652356.
11. Jackson D, White IR, Riley RD. A matrix-based method of moments for fitting the multivariate random effects model for meta-analysis and meta-regression. Biometrical Journal. 2013;55(2):231-245. doi:10.1002/bimj.201200152. PMID: 23401213.
12. Jackson D, Riley RD. A refined method for multivariate meta-analysis and meta-regression. Statistics in Medicine. 2014;33(4):541-554. doi:10.1002/sim.5957. PMID: 23996351. Correction: doi:10.1002/sim.6150.
13. Röver C, Knapp G, Friede T. Hartung-Knapp-Sidik-Jonkman approach and its modification for random-effects meta-analysis with few studies. BMC Medical Research Methodology. 2015;15(1):99. doi:10.1186/s12874-015-0091-1. PMID: 26573817.
14. Viechtbauer W. Conducting Meta-Analyses in R with the metafor Package. Journal of Statistical Software. 2010;36(3). doi:10.18637/jss.v036.i03.
15. Crippa A, Discacciati A, Larsson SC, Wolk A, Orsini N. Coffee Consumption and Mortality From All Causes, Cardiovascular Disease, and Cancer: A Dose-Response Meta-Analysis. American Journal of Epidemiology. 2014;180(8):763-775. doi:10.1093/aje/kwu194. PMID: 25156996.
16. Royston P, Altman DG. Regression Using Fractional Polynomials of Continuous Covariates: Parsimonious Parametric Modelling. Applied Statistics. 1994;43(3):429. doi:10.2307/2986270.
