# export data sets for chosen cells (same seeds as the study); own code for the generator
args <- commandArgs(TRUE); out <- args[1]
f <- list(lin=function(x) .01*x, log=function(x) .3*log(x+1), kink=function(x) ifelse(x<20,-.01*(20-x),.0002*(x-20)^2), quad=function(x) .01*x-.0001*x^2)
tau <- c(lin=.10, log=.316, kink=.22, quad=.22)
cells <- list(list("lin",8,3), list("log",3,3), list("kink",6,3), list("log",3,5), list("quad",2,3), list("lin",22,5))
res <- NULL
for (cc in cells) { s <- cc[[1]]; j <- cc[[2]]; nd <- cc[[3]]; k <- c(15,5,10,30)[(j-1)%/%7+1]
  base <- if (nd==3) 20261208 else 20261209
  for (r in 1:500) { set.seed(base+100000*j+r)
    for (i in 1:k) { lo <- runif(1,0,20); hi <- 100-runif(1,0,20); x <- c(0,sort(runif(nd,lo,hi)))
      se <- .05*(1+.1*x/100); b1 <- rnorm(1,0,tau[[s]]); u <- rnorm(nd+1,0,se)
      y <- f[[s]](x)-f[[s]](0)+b1*x/100+u-u[1]; y[1] <- 0
      res[[length(res)+1]] <- data.frame(cell=paste0(s,"_d",nd,"_k",k), rep=r, id=i, x=x, y=y) } } }
write.csv(do.call(rbind,res), out, row.names=FALSE)
