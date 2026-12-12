# Helper: second worker pool that processes the Round 3 tasks in reverse order (finished chunks are skipped),
# restricted to chunks 1-4 (100 replicates per cell; see PLAN_R3.md deviation note) and used only to shorten wall-clock time. Same computation as simulate_r3.R, which is read unchanged.
args <- commandArgs(TRUE)
src <- paste(readLines("simulate_r3.R"), collapse = "\n")
src <- sub("invisible(clusterApplyLB(cl, tasks, run_chunk))", "invisible(clusterApplyLB(cl, rev(Filter(function(t) t$chunk <= 4, tasks)), run_chunk))", src, fixed = TRUE)
stopifnot(grepl("rev(Filter(function(t) t$chunk <= 4, tasks))", src, fixed = TRUE))
commandArgs <- function(trailingOnly = FALSE) args
eval(parse(text = src))
