# POST HOC (added 12 Dec 2026 after review): does the three-knot coverage result depend on knot placement?
# Two-stage REML, equal designs with three non-reference doses, same seeds and data as simulate.R.
# Usage (from code/corrected): Rscript knot_placement.R <replicates> <cores> <out.csv>
suppressMessages({library(parallel)})
a <- commandArgs(TRUE); NREP <- as.integer(a[1]); NCORE <- as.integer(a[2]); OUT <- a[3]
s1 <- readLines("simulate.R")
eval(parse(text = s1[grep("^curves <- list", s1):(grep("^one_rep <- function", s1) - 1)]))  # curves, scen, GRID, gen
PLACE <- c("all_doses_10_50_90", "nonref_doses_10_50_90", "fixed_0_10_50")
one <- function(r, s, k, seed) {
  set.seed(seed + r)
  g <- gen(s, k); d <- g$d
  truth <- curves[[s$curve]](GRID) - curves[[s$curve]](0)
  do.call(rbind, lapply(PLACE, function(p) {
    kn <- switch(p,
      all_doses_10_50_90 = quantile(d$dose, c(.10, .50, .90), names = FALSE),
      nonref_doses_10_50_90 = quantile(d$dose[d$dose > 0], c(.10, .50, .90), names = FALSE),
      fixed_0_10_50 = c(0, 10, 50))
    B <- function(x) ns(x, knots = kn[2], Boundary.knots = kn[c(1, 3)])
    b0 <- drop(B(0)); Z <- sweep(B(d$dose), 2, b0); X <- sweep(B(GRID), 2, b0)
    st <- lapply(seq_len(k), function(i) {
      j <- which(d$id == i)[-1]; Zi <- Z[j, , drop = FALSE]; W <- solve(g$S[[i]])
      V <- tryCatch(solve(t(Zi) %*% W %*% Zi), error = function(e) NULL)
      if (is.null(V)) NULL else list(b = drop(V %*% t(Zi) %*% W %*% d$y[j]), V = V)
    })
    m <- if (any(vapply(st, is.null, TRUE))) NULL else tryCatch(suppressWarnings(mixmeta(
      do.call(rbind, lapply(st, `[[`, "b")) ~ 1, S = lapply(st, `[[`, "V"), method = "reml",
      control = list(maxiter = 500))), error = function(e) NULL)
    ok <- !is.null(m) && isTRUE(m$converged)
    if (!ok) return(data.frame(placement = p, rep = r, ok = FALSE, cov = NA, wid = NA, bias = NA, k1 = kn[1], k2 = kn[2], k3 = kn[3]))
    est <- drop(X %*% coef(m)); half <- qnorm(.975) * sqrt(rowSums((X %*% vcov(m)) * X))
    data.frame(placement = p, rep = r, ok = TRUE, cov = mean(abs(est - truth) <= half), wid = mean(2 * half),
               bias = mean(est - truth), k1 = kn[1], k2 = kn[2], k3 = kn[3])
  }))
}
cells <- expand.grid(si = seq_len(nrow(scen)), k = c(15, 5, 10, 30))
cl <- makeCluster(NCORE)
invisible(clusterEvalQ(cl, suppressMessages({library(mixmeta); library(splines)})))
clusterExport(cl, c("curves", "gen", "one", "GRID", "PLACE"))
res <- do.call(rbind, lapply(which(cells$k %in% c(5, 15, 30)), function(j) {
  s <- scen[cells$si[j], ]; k <- cells$k[j]; seed <- 20261208 + 100000 * j
  x <- do.call(rbind, parLapplyLB(cl, seq_len(NREP), one, s = s, k = k, seed = seed, chunk.size = 10))
  do.call(rbind, lapply(split(x, x$placement), function(z) { o <- z[z$ok, ]
    data.frame(scenario = s$scenario, k = k, placement = z$placement[1], n_ok = nrow(o), n_rep = NREP,
      coverage = mean(o$cov), coverage_mcse = sd(o$cov) / sqrt(nrow(o)), median_width = median(o$wid), bias = mean(o$bias),
      knot1 = mean(z$k1), knot2 = mean(z$k2), knot3 = mean(z$k3), seed = seed) }))
}))
stopCluster(cl)
write.csv(res, OUT, row.names = FALSE)
cat("ALL DONE\n")
