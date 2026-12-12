# Corrected dose-response meta-analysis simulation (journal revision, December 2026).
# First stage: generalised least squares per study with the shared-reference covariance.
# Second stage: mixmeta. This is the two-stage analysis done by dosresmeta (checked in
# check_equivalence.R); one-stage REML is numerically the same model here and is checked
# there too, not simulated separately. Only the Jackson-Riley scale correction is coded here.
# Usage: Rscript simulate.R <replicates> <cores> <outdir>
suppressMessages({library(mixmeta); library(splines); library(parallel)})
args <- commandArgs(TRUE)
NREP <- as.integer(args[1]); NCORE <- as.integer(args[2]); OUT <- args[3]
dir.create(OUT, showWarnings = FALSE, recursive = TRUE)

curves <- list(
  linear    = function(x) 0.01 * x,
  quadratic = function(x) 0.01 * x - 0.0001 * x^2,
  log       = function(x) 0.3 * log(x + 1),
  threshold = function(x) 0.01 * pmax(x - 50, 0),
  ushape    = function(x) 0.0002 * (x - 50)^2,
  jshape    = function(x) ifelse(x < 20, -0.01 * (20 - x), 0.0002 * (x - 20)^2))
scen <- data.frame(
  scenario = c("1_linear", "2_quadratic", "3_log", "4_threshold", "5_ushape", "6_jshape", "7_curved_het"),
  curve    = c("linear", "quadratic", "log", "threshold", "ushape", "jshape", "quadratic"),
  tau      = c(0.10, 0.22, 0.316, 0.22, 0.22, 0.22, 0.22),
  tau_quad = c(0, 0, 0, 0, 0, 0, 0.22))
GRID <- seq(10, 100, 10)

gen <- function(s, k) {
  f <- curves[[s$curve]]
  do.call(rbind, lapply(seq_len(k), function(i) {
    lo <- runif(1, 0, 20); hi <- 100 - runif(1, 0, 20)
    x <- c(0, sort(runif(3, lo, hi)))
    se <- 0.05 * (1 + 0.1 * x / 100)
    b1 <- rnorm(1, 0, s$tau); b2 <- if (s$tau_quad > 0) rnorm(1, 0, s$tau_quad) else 0
    u <- rnorm(4, 0, se)                                  # arm-level errors
    y <- f(x) - f(0) + b1 * x / 100 + b2 * (x / 100)^2 + u - u[1]
    S <- matrix(se[1]^2, 3, 3) + diag(se[2:4]^2)          # shared reference arm
    list(d = data.frame(id = i, dose = x, y = c(0, y[2:4]), se = c(NA, sqrt(diag(S)))), S = S)
  }) -> lst)
  list(d = do.call(rbind, lapply(lst, `[[`, "d")), S = lapply(lst, `[[`, "S"))
}

one_rep <- function(r, s, k, seed) {
  set.seed(seed + r)
  g <- gen(s, k); d <- g$d
  kn <- quantile(d$dose, c(.10, .50, .90), names = FALSE)
  B <- function(x) ns(x, knots = kn[2], Boundary.knots = kn[c(1, 3)])
  b0 <- drop(B(0))
  Z <- sweep(B(d$dose), 2, b0)                            # basis relative to dose 0
  X <- sweep(B(GRID), 2, b0)
  truth <- curves[[s$curve]](GRID) - curves[[s$curve]](0)
  st <- lapply(seq_len(k), function(i) {
    j <- which(d$id == i)[-1]; Zi <- Z[j, , drop = FALSE]; W <- solve(g$S[[i]])
    V <- solve(t(Zi) %*% W %*% Zi)
    list(b = drop(V %*% t(Zi) %*% W %*% d$y[j]), V = V)
  })
  bm <- do.call(rbind, lapply(st, `[[`, "b")); Vl <- lapply(st, `[[`, "V")
  fit <- function(method) tryCatch(suppressWarnings(
    mixmeta(bm ~ 1, S = Vl, method = method, control = list(maxiter = 500))), error = function(e) NULL)
  summ <- function(name, m, scale = 1, crit = qnorm(.975)) {
    est <- drop(X %*% coef(m)); se <- sqrt(scale * rowSums((X %*% vcov(m)) * X))
    data.frame(rep = r, method = name, dose = GRID, truth = truth, est = est,
               lo = est - crit * se, hi = est + crit * se, ok = TRUE)
  }
  fail <- function(name) data.frame(rep = r, method = name, dose = GRID, truth = truth,
                                    est = NA, lo = NA, hi = NA, ok = FALSE)
  out <- list()
  fx <- fit("fixed"); out$fx <- if (is.null(fx)) fail("two_fixed") else summ("two_fixed", fx)
  mm <- fit("mm");    out$mm <- if (is.null(mm)) fail("two_mm") else summ("two_mm", mm)
  re <- fit("reml")
  if (is.null(re) || !isTRUE(re$converged)) {
    out$re <- fail("two_reml"); out$hk <- fail("two_reml_jr"); out$hkf <- fail("two_reml_jr_floor")
  } else {
    out$re <- summ("two_reml", re)
    # Jackson-Riley: weighted residual sum of squares under the random-effects weights
    mu <- drop(coef(re)); p <- length(mu); Q <- 0
    for (i in seq_len(k)) { res <- bm[i, ] - mu; Q <- Q + drop(t(res) %*% solve(Vl[[i]] + re$Psi, res)) }
    df <- k * p - p
    out$hk  <- summ("two_reml_jr", re, scale = Q / df, crit = qt(.975, df))
    out$hkf <- summ("two_reml_jr_floor", re, scale = max(1, Q / df), crit = qt(.975, df))
  }
  do.call(rbind, out)
}

cells <- expand.grid(si = seq_len(nrow(scen)), k = c(15, 5, 10, 30))
cl <- makeCluster(NCORE)
invisible(clusterEvalQ(cl, suppressMessages({library(mixmeta); library(splines)})))
clusterExport(cl, c("curves", "gen", "one_rep", "GRID"))
for (j in seq_len(nrow(cells))) {
  s <- scen[cells$si[j], ]; k <- cells$k[j]
  path <- file.path(OUT, sprintf("%s_k%02d.csv", s$scenario, k))
  if (file.exists(path)) next
  seed <- 20261208 + 100000 * j
  res <- do.call(rbind, parLapplyLB(cl, seq_len(NREP), one_rep, s = s, k = k, seed = seed, chunk.size = 10))
  # per replicate x method summaries, then Monte Carlo SEs across replicates
  res$cov <- res$truth >= res$lo & res$truth <= res$hi
  res$wid <- res$hi - res$lo; res$err <- res$est - res$truth; res$err2 <- res$err^2
  rp <- aggregate(cbind(cov, wid, err, err2) ~ rep + method, data = res[res$ok, ], FUN = mean)
  agg <- do.call(rbind, lapply(split(rp, rp$method), function(a) data.frame(
    scenario = s$scenario, k = k, method = a$method[1], n_ok = nrow(a), n_rep = NREP,
    coverage = mean(a$cov), coverage_mcse = sd(a$cov) / sqrt(nrow(a)),
    mean_width = mean(a$wid), median_width = median(a$wid),
    bias = mean(a$err), rmse = sqrt(mean(a$err2)), seed = seed)))
  write.csv(agg, path, row.names = FALSE)
  at <- aggregate(cbind(cov, wid, err) ~ dose + method, data = res[res$ok, ], FUN = mean)
  write.csv(cbind(scenario = s$scenario, k = k, at), sub(".csv$", ".bydose", path), row.names = FALSE)
  cat("done", s$scenario, k, "\n")
}
stopCluster(cl)
writeLines(capture.output(sessionInfo()), file.path(OUT, "sessionInfo.txt"))
