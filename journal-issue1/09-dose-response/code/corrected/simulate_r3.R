# Round 3 additions (see ../../PLAN_R3.md). Part A: one-stage comparator on the existing equal designs.
# Part B: unequal designs (varying numbers of doses and precision). Resumable chunks of 25 replicates.
# Usage (from code/corrected): Rscript simulate_r3.R <replicates> <cores> <outdir> <A|B|AB>
suppressMessages({library(parallel)})
args <- commandArgs(TRUE)
NREP <- as.integer(args[1]); NCORE <- as.integer(args[2]); OUT <- args[3]; PART <- args[4]
CHUNK <- 25
dir.create(OUT, showWarnings = FALSE, recursive = TRUE)
s1 <- readLines("simulate.R")
eval(parse(text = s1[grep("^curves <- list", s1):(grep("^gen <- function", s1) - 1)]))   # curves, scen, GRID
s2 <- readLines("simulate_knots.R")
eval(parse(text = s2[grep("^PROBS", s2):(grep("^METHODS", s2) - 1)]))                     # PROBS, gen (equal design)
eval(parse(text = s2[grep("^METHODS", s2):(grep("^run_chunk", s2) - 1)]))                 # METHODS, one_fit (two-stage)

# unequal design: 2-5 non-reference doses per study, study-specific precision multiplier
gen_u <- function(s, k) {
  f <- curves[[s$curve]]
  lst <- lapply(seq_len(k), function(i) {
    nd <- sample(2:5, 1); m <- exp(0.5 * rnorm(1))
    lo <- runif(1, 0, 20); hi <- 100 - runif(1, 0, 20)
    x <- c(0, sort(runif(nd, lo, hi)))
    se <- 0.05 * m * (1 + 0.1 * x / 100)
    b1 <- rnorm(1, 0, s$tau); b2 <- if (s$tau_quad > 0) rnorm(1, 0, s$tau_quad) else 0
    u <- rnorm(nd + 1, 0, se)
    y <- f(x) - f(0) + b1 * x / 100 + b2 * (x / 100)^2 + u - u[1]
    S <- matrix(se[1]^2, nd, nd) + diag(se[-1]^2)
    list(d = data.frame(id = i, dose = x, y = c(0, y[-1]), se = c(NA, sqrt(diag(S)))), S = S)
  })
  list(d = do.call(rbind, lapply(lst, `[[`, "d")), S = lapply(lst, `[[`, "S"))
}

onestage_fit <- function(g, s, k, nk) {
  suppressMessages(library(dosresmeta)); suppressMessages(library(splines))
  d <- g$d
  kn <- quantile(d$dose, PROBS[[as.character(nk)]], names = FALSE)
  B <- function(x) ns(x, knots = kn[2:(nk - 1)], Boundary.knots = kn[c(1, nk)])
  b0 <- drop(B(0)); d$z <- sweep(B(d$dose), 2, b0); X <- sweep(B(GRID), 2, b0)
  truth <- curves[[s$curve]](GRID) - curves[[s$curve]](0)
  m <- tryCatch(suppressWarnings(dosresmeta(y ~ z, id = id, se = se, data = d, Slist = g$S, covariance = "user",
                method = "reml", proc = "1stage", control = list(maxiter = 500))), error = function(e) NULL)
  ok <- FALSE; est <- half <- rep(NA_real_, length(GRID))
  if (!is.null(m) && isTRUE(m$converged)) {
    est <- drop(X %*% coef(m)); half <- qnorm(.975) * sqrt(rowSums((X %*% vcov(m)) * X))
    ok <- all(is.finite(est)) && all(is.finite(half))
    if (!ok) est <- half <- rep(NA_real_, length(GRID))
  }
  err <- est - truth; cv <- as.integer(abs(err) <= half)
  row <- data.frame(method = "one_reml", ok = ok, cov = mean(cv), wid = mean(2 * half), err = mean(err), err2 = mean(err^2))
  for (q in seq_along(GRID)) { row[[paste0("cov", GRID[q])]] <- cv[q]; row[[paste0("err", GRID[q])]] <- err[q] }
  row
}

run_chunk <- function(t) {
  path <- file.path(t$out, sprintf("%s_%s_k%02d_c%02d.csv", t$tag, t$s$scenario, t$k, t$chunk))
  if (file.exists(path)) return(invisible(NULL))
  reps <- ((t$chunk - 1) * t$size + 1):(t$chunk * t$size)
  out <- do.call(rbind, lapply(reps, function(r) {
    set.seed(t$seed + r)
    if (t$part == "A") {
      g <- gen(t$s, t$k, t$nd)
      do.call(rbind, lapply(t$knots, function(nk) cbind(design = t$tag, scenario = t$s$scenario, k = t$k, rep = r,
              seed = t$seed + r, knots = nk, onestage_fit(g, t$s, t$k, nk))))
    } else {
      g <- gen_u(t$s, t$k)
      rows <- list(cbind(design = t$tag, scenario = t$s$scenario, k = t$k, rep = r, seed = t$seed + r, knots = 3, one_fit(g, t$s, t$k, 3)))
      for (nk in 3:5) rows[[length(rows) + 1]] <- cbind(design = t$tag, scenario = t$s$scenario, k = t$k, rep = r,
                                                       seed = t$seed + r, knots = nk, onestage_fit(g, t$s, t$k, nk))
      do.call(rbind, rows)
    }
  }))
  tmp <- paste0(path, ".tmp"); write.csv(out, tmp, row.names = FALSE); file.rename(tmp, path)
  invisible(NULL)
}

KS <- c(5, 15, 30)
tasks <- list()
cells <- expand.grid(si = seq_len(nrow(scen)), k = c(15, 5, 10, 30))   # cell index j as in simulate_knots.R
for (chunk in seq_len(NREP / CHUNK)) for (j in seq_len(nrow(cells))) {
  if (!(cells$k[j] %in% KS)) next
  s <- scen[cells$si[j], ]
  if (grepl("A", PART)) for (nd in c(3, 5)) tasks[[length(tasks) + 1]] <- list(part = "A", tag = paste0("A", nd), nd = nd,
      knots = if (nd == 3) c(3, 4) else c(3, 4, 5), chunk = chunk, size = CHUNK, s = s, k = cells$k[j],
      seed = (if (nd == 3) 20261208 else 20261209) + 100000 * j, out = OUT)
  if (grepl("B", PART)) tasks[[length(tasks) + 1]] <- list(part = "B", tag = "B", chunk = chunk, size = CHUNK, s = s,
      k = cells$k[j], seed = 20261210 + 100000 * j, out = OUT)
}
LIM <- Sys.getenv("R3_LIMIT"); if (nzchar(LIM)) tasks <- tasks[seq_len(min(as.integer(LIM), length(tasks)))]   # timing pilot only
cl <- makeCluster(NCORE)
invisible(clusterEvalQ(cl, suppressMessages({library(mixmeta); library(splines); library(dosresmeta)})))
clusterExport(cl, c("curves", "gen", "gen_u", "one_fit", "onestage_fit", "run_chunk", "GRID", "PROBS", "METHODS"))
invisible(clusterApplyLB(cl, tasks, run_chunk))
stopCluster(cl)
writeLines(capture.output(sessionInfo()), file.path(OUT, "sessionInfo.txt"))
cat("ALL DONE", length(tasks), "tasks\n")
