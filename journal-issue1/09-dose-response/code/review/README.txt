Independent checks made at review (9 December 2026). Nothing here changes the simulation results.

WORK = any empty folder; copy these scripts into it. PAPER = the folder 09-dose-response.

  Rscript export.R WORK/data.csv      regenerate data sets of six cells from the study seeds
  python cmp.py    WORK PAPER         own estimators (Python) against results/knots, replicate by replicate
  python mmchk.py  WORK PAPER         moment estimator: differences occur only where the matrix was truncated
  python sing.py   WORK PAPER         first-stage failures and weakly identified studies
  python multi.py  WORK PAPER         REML from several starting values (each cell capped at 75 s,
                                      so the number of data sets checked depends on the machine)
  Rscript local.R  WORK/data.csv      two data sets where mixmeta stopped at a lower local maximum
  python fresh.py  WORK PAPER         new simulation of four cells with a new generator and seed
  python verify_numbers.py PAPER      tables and text figures against the result files

Run with OMP_NUM_THREADS=1. mine.py is read by the other Python scripts.
verify_numbers.py reports one cell of Table 6 (96.75% printed as 96.8): a half-way rounding case, not an error.
It reads the manuscript tables, which this review did not change.
