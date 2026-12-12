# Knot-number extension (see ../../DESIGN_KNOTS.md). Same generator and estimators as simulate.R,
# with the number of non-reference doses and the number of knots as arguments.
# Every chunk of 25 replicates is written when finished; re-running skips finished chunks.
# Usage (from code/corrected): Rscript simulate_knots.R <replicates> <cores> <outdir>
suppressMessages(library(parallel))
args <- commandArgs(TRUE)
NREP <- as.integer(args[1]); NCORE <- as.integer(args[2]); OUT <- args[3]
CHUNK <- 25
dir.create(OUT, showWarnings = FALSE, recursive = TRUE)
src <- readLines("simulate.R")
eval(parse(text = src[grep("^curves <- list", src):(grep("^gen <- function", src) - 1)]))   # curves, scen, GRID
PROBS <- list(`3` = c(.10, .50, .90), `4` = c(.05, .35, .65, .95), `5` = c(.05, .275, .50, .725, .95))

gen <- function(s, k, nd) {
  f <- curves[[s$curve]]
  lst <- lapply(seq_len(k), function(i) {
    lo <- runif(1, 0, 20); hi <- 100 - runif(1, 0, 20)
    x <- c(0, sort(runif(nd, lo, hi)))
    se <- 0.05 * (1 + 0.1 * x / 100)
    b1 <- rnorm(1, 0, s$tau); b2 <- if (s$tau_quad > 0) rnorm(1, 0, s$tau_quad) else 0
    u <- rnorm(nd + 1, 0, se)
    y <- f(x) - f(0) + b1 * x / 100 + b2 * (x / 100)^2 + u - u[1]
    S <- matrix(se[1]^2, nd, nd) + diag(se[-1]^2)
    list(d = data.frame(id = i, dose = x, y = c(0, y[-1]), se = c(NA, sqrt(diag(S)))), S = S)
  })
  list(d = do.call(rbind, lapply(lst, `[[`, "d")), S = lapply(lst, `[[`, "S"))
}

METHODS <- c("two_fixed", "two_mm", "two_reml", "two_reml_jr", "two_reml_jr_floor")

one_fit <- function(g, s, k, nk) {
  d <- g$d
  kn <- quantile(d$dose, PROBS[[as.character(nk)]], names = FALSE)
  B <- function(x) ns(x, knots = kn[2:(nk - 1)], Boundary.knots = kn[c(1, nk)])
  b0 <- drop(B(0))
  Z <- sweep(B(d$dose), 2, b0); X <- sweep(B(GRID), 2, b0)
  truth <- curves[[s$curve]](GRID) - curves[[s$curve]](0)
  res <- setNames(vector("list", length(METHODS)), METHODS)
  st <- tryCatch(lapply(seq_len(k), function(i) {
    j <- which(d$id == i)[-1]; Zi <- Z[j, , drop = FALSE]; W <- solve(g$S[[i]])
    V <- solve(t(Zi) %*% W %*% Zi)
    list(b = drop(V %*% t(Zi) %*% W %*% d$y[j]), V = V)
  }), error = function(e) NULL)
  if (!is.null(st)) {
    bm <- do.call(rbind, lapply(st, `[[`, "b")); Vl <- lapply(st, `[[`, "V")
    fit <- function(method) tryCatch(suppressWarnings(
      mixmeta(bm ~ 1, S = Vl, method = method, control = list(maxiter = 500))), error = function(e) NULL)
    summ <- function(m, scale = 1, crit = qnorm(.975)) {
      est <- drop(X %*% coef(m)); se <- sqrt(scale * rowSums((X %*% vcov(m)) * X))
      list(est = est, half = crit * se)
    }
    fx <- fit("fixed"); if (!is.null(fx)) res$two_fixed <- summ(fx)
    mm <- fit("mm");    if (!is.null(mm)) res$two_mm <- summ(mm)
    re <- fit("reml")
    if (!is.null(re) && isTRUE(re$converged)) {
      res$two_reml <- summ(re)
      mu <- drop(coef(re)); p <- length(mu); Q <- 0
      Q <- tryCatch({ for (i in seq_len(k)) { r <- bm[i, ] - mu; Q <- Q + drop(t(r) %*% solve(Vl[[i]] + re$Psi, r)) }; Q },
                    error = function(e) NA)
      if (is.finite(Q)) {
        df <- k * p - p
        res$two_reml_jr <- summ(re, scale = Q / df, crit = qt(.975, df))
        res$two_reml_jr_floor <- summ(re, scale = max(1, Q / df), crit = qt(.975, df))
      }
    }
  }
  do.call(rbind, lapply(METHODS, function(m) {
    a <- res[[m]]
    ok <- !is.null(a) && all(is.finite(a$est)) && all(is.finite(a$half))
    est <- if (ok) a$est else rep(NA_real_, length(GRID)); half <- if (ok) a$half else rep(NA_real_, length(GRID))
    err <- est - truth; cv <- as.integer(abs(err) <= half)
    row <- data.frame(method = m, ok = ok, cov = mean(cv), wid = mean(2 * half), err = mean(err), err2 = mean(err^2))
    for (q in seq_along(GRID)) { row[[paste0("cov", GRID[q])]] <- cv[q]; row[[paste0("err", GRID[q])]] <- err[q] }
    row
  }))
}

run_chunk <- function(t) {
  path <- file.path(t$out, sprintf("d%d_%s_k%02d_c%02d.csv", t$nd, t$s$scenario, t$k, t$chunk))
  if (file.exists(path)) return(invisible(NULL))
  knots <- if (t$nd == 3) c(3, 4) else c(3, 4, 5)
  out <- do.call(rbind, lapply(((t$chunk - 1) * t$size + 1):(t$chunk * t$size), function(r) {
    set.seed(t$seed + r); g <- gen(t$s, t$k, t$nd)
    do.call(rbind, lapply(knots, function(nk) cbind(design = t$nd, scenario = t$s$scenario, k = t$k, rep = r,
                                                    seed = t$seed + r, knots = nk, one_fit(g, t$s, t$k, nk))))
  }))
  tmp <- paste0(path, ".tmp"); write.csv(out, tmp, row.names = FALSE); file.rename(tmp, path)
  invisible(NULL)
}

cells <- expand.grid(si = seq_len(nrow(scen)), k = c(15, 5, 10, 30))   # same order as simulate.R
tasks <- list()
for (nd in c(3, 5)) for (chunk in seq_len(NREP / CHUNK)) for (j in seq_len(nrow(cells))) {
  base <- if (nd == 3) 20261208 else 20261209
  tasks[[length(tasks) + 1]] <- list(nd = nd, chunk = chunk, size = CHUNK, s = scen[cells$si[j], ], k = cells$k[j],
                                     seed = base + 100000 * j, out = OUT)
}
cl <- makeCluster(NCORE)
invisible(clusterEvalQ(cl, suppressMessages({library(mixmeta); library(splines)})))
clusterExport(cl, c("curves", "gen", "one_fit", "run_chunk", "GRID", "PROBS", "METHODS"))
invisible(clusterApplyLB(cl, tasks, run_chunk))
stopCluster(cl)
writeLines(capture.output(sessionInfo()), file.path(OUT, "sessionInfo.txt"))
cat("ALL DONE", length(tasks), "tasks\n")
