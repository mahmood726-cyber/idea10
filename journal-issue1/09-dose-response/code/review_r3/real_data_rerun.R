# Round 3, part C: two open datasets shipped with dosresmeta (alcohol_crc, coffee_mort). No truth exists; only agreement between methods.
# Usage (from code/corrected): Rscript real_data.R
suppressMessages({library(dosresmeta); library(mixmeta); library(splines)})
PROBS <- list(`3` = c(.10, .50, .90), `4` = c(.05, .35, .65, .95))
sets <- list(alcohol_crc = list(n = "peryears"), coffee_mort = list(n = "n"))
out <- NULL; info <- NULL
for (nm in names(sets)) {
  data(list = nm); d <- get(nm); d$id <- factor(d$id); d$nn <- d[[sets[[nm]]$n]]
  nonref <- d$dose[!is.na(d$se) & d$se > 0]
  grid <- seq(0, max(d$dose), length.out = 60)
  for (nk in 3:4) {
    kn <- quantile(d$dose, PROBS[[as.character(nk)]], names = FALSE)
    B <- function(x) ns(x, knots = kn[2:(nk - 1)], Boundary.knots = kn[c(1, nk)])
    d$z <- B(d$dose); X <- sweep(B(grid), 2, drop(B(0)))
    add <- function(method, est, half, tag = "") out <<- rbind(out, data.frame(dataset = nm, knots = nk, method = method,
          dose = grid, logrr = est, lo = est - half, hi = est + half))
    fit <- function(me, pr) tryCatch(suppressWarnings(dosresmeta(logrr ~ z, id = id, type = type, se = se, cases = cases, n = nn,
           data = d, proc = pr, method = me, control = list(maxiter = 500))), error = function(e) NULL)
    sm <- function(m, scale = 1, crit = qnorm(.975)) list(est = drop(X %*% coef(m)), half = crit * sqrt(scale * rowSums((X %*% vcov(m)) * X)))
    status <- c()
    for (me in c("fixed", "mm", "reml")) {
      m <- fit(me, "2stage"); status[paste0("two_", me)] <- !is.null(m) && (me != "reml" || isTRUE(m$converged))
      if (status[paste0("two_", me)]) { a <- sm(m); add(paste0("two_", me), a$est, a$half) }
      if (me == "reml" && !is.null(m) && isTRUE(m$converged)) {
        k <- nlevels(d$id); p <- ncol(m$bi); mu <- coef(m); Q <- 0
        for (i in seq_len(k)) { r <- m$bi[i, ] - mu; Q <- Q + drop(t(r) %*% solve(m$Si[[i]] + m$Psi, r)) }
        df <- k * p - p
        a <- sm(m, scale = max(1, Q / df), crit = qt(.975, df)); add("two_reml_jr_floor", a$est, a$half)
        a <- sm(m, scale = Q / df, crit = qt(.975, df)); add("two_reml_jr", a$est, a$half)
        info <- rbind(info, data.frame(dataset = nm, knots = nk, k = k, p = p, Q = Q, df = df, factor = Q / df))
      }
    }
    m <- fit("reml", "1stage"); status["one_reml"] <- !is.null(m) && isTRUE(m$converged)
    if (status["one_reml"]) { a <- sm(m); add("one_reml", a$est, a$half) }
    cat(nm, "knots", nk, "fitted:", paste(names(status), status, collapse = "; "), "\n")
  }
}
write.csv(out, "../../results/r3_rerun_check/real_curves.csv", row.names = FALSE)
write.csv(info, "../../results/r3_rerun_check/real_jr_factor.csv", row.names = FALSE)
writeLines(capture.output(sessionInfo()), "../../results/r3_rerun_check/real_sessionInfo.txt")
