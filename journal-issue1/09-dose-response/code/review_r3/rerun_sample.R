# Referee re-run of a sample of Round 3 chunks into a separate folder (simulate_r3.R read unchanged).
# Usage (from code/corrected): Rscript ../review_r3/rerun_sample.R
src <- paste(readLines("simulate_r3.R"), collapse = "\n")
pick <- 'want <- c("A3_3_log_k30_c02","A5_6_jshape_k15_c03","A5_1_linear_k05_c04","B_3_log_k15_c03","B_1_linear_k30_c04","A3_4_threshold_k30_c03")\n tasks <- Filter(function(t) sprintf("%s_%s_k%02d_c%02d", t$tag, t$s$scenario, t$k, t$chunk) %in% want, tasks)\n'
src <- sub("LIM <- Sys.getenv", paste0(pick, "LIM <- Sys.getenv"), src, fixed = TRUE)
commandArgs <- function(trailingOnly = FALSE) c("100", "1", "../../results/r3_rerun_check", "AB")
eval(parse(text = src))
