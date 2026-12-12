# 100 simulated data sets: (a) this study's two-stage code vs dosresmeta two-stage,
# (b) dosresmeta one-stage REML vs two-stage REML.
suppressMessages({library(dosresmeta); library(mixmeta); library(splines)})
src <- readLines("simulate.R")
from <- grep("^curves <- list", src); to <- grep("^cells <- expand.grid", src) - 1
eval(parse(text = src[from:to]))
out <- do.call(rbind, lapply(1:100, function(r) {
  s <- scen[(r - 1) %% 7 + 1, ]; k <- c(5, 10, 15)[(r - 1) %% 3 + 1]
  set.seed(777 + r); g <- gen(s, k); d <- g$d
  kn <- quantile(d$dose, c(.10, .50, .90), names = FALSE)
  d$z <- ns(d$dose, knots = kn[2], Boundary.knots = kn[c(1, 3)])
  fit <- function(me, pr) suppressWarnings(dosresmeta(y ~ z, id = id, se = se, data = d, Slist = g$S,
    covariance = "user", method = me, proc = pr, control = list(maxiter = 500)))
  t2 <- fit("reml", "2stage"); o1 <- fit("reml", "1stage")
  mine <- one_rep(0, s, k, 777 + r)                      # same seed, same data
  X <- sweep(ns(GRID, knots = kn[2], Boundary.knots = kn[c(1, 3)]), 2,
             drop(ns(0, knots = kn[2], Boundary.knots = kn[c(1, 3)])))
  e2 <- drop(X %*% coef(t2)); e1 <- drop(X %*% coef(o1))
  s2 <- sqrt(rowSums((X %*% vcov(t2)) * X)); s1 <- sqrt(rowSums((X %*% vcov(o1)) * X))
  m <- mine[mine$method == "two_reml", ]
  data.frame(rep = r, k = k, code_vs_dosresmeta = max(abs(m$est - e2), abs((m$hi - m$lo) / (2 * qnorm(.975)) - s2)),
             onestage_vs_twostage_est = max(abs(e1 - e2)), onestage_vs_twostage_se = max(abs(s1 - s2)),
             converged = isTRUE(t2$converged) && isTRUE(o1$converged))
}))
write.csv(out, "../../results/equivalence_check.csv", row.names = FALSE)
print(summary(out[, -(1:2)]))
