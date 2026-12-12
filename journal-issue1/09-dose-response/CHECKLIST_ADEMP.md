# ADEMP checklist (Morris, White, Crowther. Stat Med 2019;38:2074-2102), updated 10 December 2026 (Round 3)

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
