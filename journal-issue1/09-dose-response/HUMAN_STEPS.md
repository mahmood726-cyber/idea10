# Human steps for paper 09 (total about 3 hours)

These are the checks a person must do before submission. None needs new analysis.

1. **Independent re-run from the seeds (about 1 hour of compute).** In `code/corrected`, run `Rscript simulate_r3.R 25 4 <new folder> A` (one chunk of 25 replicates per cell, part A only) and compare each file with the first chunk (`..._c01.csv`) in `results/r3` (coverage, width and bias should match to rounding; one-stage fits may differ in the last digits across machines). Record the R and package versions used. A second person is better than the author.
2. **Second-analyst check of the real-data fit (about 1 hour).** Re-fit `alcohol_crc` and `coffee_mort` with `dosresmeta` (three knots at the 10th, 50th, 90th percentiles of all doses) without using `real_data.R`, and compare the pooled relative risk and interval at the doses in the real-data table. Confirm the number of studies and the study types by reading the package help pages.
3. **Read-through (about 30 minutes).** Confirm the reference list against the journal's style; read the Jackson-Riley correction notice (doi:10.1002/sim.6150) to confirm it does not change the scaling factor used; check the Harrell percentiles against the book.
4. **Owner facts (about 30 minutes).** Authors, order, affiliations, ORCID, corresponding author, CRediT roles, funding, repository and DOI, and the editor competing-interest handling (independent handling editor; the owner as a middle author).
