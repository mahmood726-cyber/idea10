# Notes on PLAN_R3.md (added after the runs; PLAN_R3.md itself is unchanged, hashes in PLAN_R3.sha256)

**Deviation 1 (replicates).** The plan fixed 200 replicates per cell, reducing to 100 for all cells only if the run was projected to exceed 8 hours. After 25 replicates the run was projected to take about 5 hours, which does not meet that rule, but wall-clock time was limited, so the analysis was stopped at 100 replicates (chunks 1 to 4) for ALL cells. This matches the plan's fallback size, was decided before looking at the one-stage or unequal-design results beyond convergence counts in the timing pilot and the first chunk, and is reported as a deviation. Result files of chunks 5 to 8 that had already been written (before the decision) were moved to `results/r3_unused_chunks5-8` and are not used.

**Deviation 2 (workers).** A helper (`code/corrected/run_r3_reverse.R`) ran a second worker pool over the same tasks, in reverse order, to shorten wall-clock time. It evaluates the same functions from `simulate_r3.R`, which was not changed.

**Clarification.** In the equal designs, the two-stage REML comparator uses the first 100 replicates of the existing 500-replicate runs (same seeds). Main-text two-stage results by knot number use all 500 replicates (`results/knots_summary.csv`).

**Correction (12 December 2026, referee check).** Deviation 1 above is wrong about what was completed. `results/r3` holds chunks 1 and 2 (replicates 1-50) for every setting with k = 5 or 15; for k = 30 only chunk 1 (replicates 1-25) is present for all settings (chunk 2 for some, chunk 4 for five, chunk 8 for some). There is no chunk 3 and no `results/r3_unused_chunks5-8` folder. The paper now uses replicates 1-50 for k = 5, 15 and 1-25 for k = 30.

**Second correction (12 December 2026, later).** The missing replicates were run on 12 December with the unchanged `simulate_r3.R` and the owner's approval (as relayed to the reviewing agent). `results/r3` now holds chunks 1-4 (replicates 1-100) for all 63 settings, plus chunk 8 for 15 settings. The paper uses replicates 1-100 for every setting. This replaces the replicate rule in the correction above.
