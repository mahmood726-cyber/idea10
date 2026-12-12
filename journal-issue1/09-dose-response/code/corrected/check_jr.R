# With one coefficient per study the Jackson-Riley scale factor must equal the Knapp-Hartung one.
# The lines that compute Q are the ones used in simulate.R / simulate_knots.R; compared with metafor
# at the same between-study variance.
suppressMessages({library(mixmeta); library(metafor)})
set.seed(4)
d <- t(sapply(1:200, function(r) {
  k <- sample(c(5, 10, 15, 30), 1); v <- runif(k, .01, .09); y <- rnorm(k, .3, sqrt(v + .04))
  bm <- matrix(y, k, 1); Vl <- lapply(v, function(a) matrix(a))
  re <- mixmeta(bm ~ 1, S = Vl, method = "reml", control = list(maxiter = 500, reltol = 1e-14))
  mu <- drop(coef(re)); p <- length(mu); Q <- 0
  for (i in seq_len(k)) { res <- bm[i, ] - mu; Q <- Q + drop(t(res) %*% solve(Vl[[i]] + re$Psi, res)) }
  df <- k * p - p
  half <- qt(.975, df) * sqrt(Q / df * vcov(re)[1, 1])
  m <- rma(y, v, tau2 = drop(re$Psi), test = "knha")   # same between-study variance: isolates the correction
  c(est = abs(mu - m$b[1]), half = abs(half - (m$ci.ub - m$ci.lb) / 2))
}))
cat("200 data sets; maximum absolute difference from metafor: estimate", max(d[, 1]), "half-width", max(d[, 2]), "\n")
write.csv(d, "../../results/jr_univariate_check.csv", row.names = FALSE)
