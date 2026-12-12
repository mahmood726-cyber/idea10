# Feasibility pilot (convergence and time only): one-stage REML, five knots, three non-reference doses per study.
suppressMessages({library(dosresmeta); library(splines)})
src <- readLines("simulate.R")
eval(parse(text = src[grep("^curves <- list", src):(grep("^one_rep <- function", src) - 1)]))
out <- NULL
for (k in c(5, 15, 30)) for (r in 1:10) {
  set.seed(5000 + r); g <- gen(scen[2, ], k); d <- g$d
  kn <- quantile(d$dose, c(.05, .275, .5, .725, .95), names = FALSE)
  d$z <- ns(d$dose, knots = kn[2:4], Boundary.knots = kn[c(1, 5)])
  m <- tryCatch(suppressWarnings(dosresmeta(y ~ z, id = id, se = se, data = d, Slist = g$S, covariance = "user",
                method = "reml", proc = "1stage", control = list(maxiter = 500))), error = function(e) NULL)
  out <- rbind(out, data.frame(k = k, rep = r, error = is.null(m), converged = !is.null(m) && isTRUE(m$converged),
                               iterations = if (is.null(m)) NA else m$niter))
}
write.csv(out, "../../results/pilot_onestage_5knots.csv", row.names = FALSE)
cat("converged", sum(out$converged), "of", nrow(out), "\n")
