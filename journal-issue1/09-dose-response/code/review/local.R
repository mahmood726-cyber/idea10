suppressMessages({library(mixmeta); library(splines)})
d <- read.csv(commandArgs(TRUE)[1]); d <- d[d$cell=="log_d3_k15",]
for (r in c(285,409)) { a <- d[d$rep==r,]; kn <- quantile(a$x,c(.1,.5,.9),names=FALSE)
  B <- function(x) ns(x,knots=kn[2],Boundary.knots=kn[c(1,3)]); b0 <- drop(B(0))
  st <- lapply(1:15,function(i){h<-a[a$id==i,]; x<-h$x[-1]; Z<-sweep(B(x),2,b0); se<-.05*(1+.1*h$x/100); S<-se[1]^2+diag(se[-1]^2); W<-solve(S); V<-solve(t(Z)%*%W%*%Z); list(b=drop(V%*%t(Z)%*%W%*%h$y[-1]),V=V)})
  bm <- do.call(rbind,lapply(st,`[[`,"b")); Vl <- lapply(st,`[[`,"V")
  m <- mixmeta(bm~1,S=Vl,method="reml",control=list(maxiter=500))
  X <- sweep(B(seq(10,100,10)),2,b0)
  g <- list(default=m, longIGLS=mixmeta(bm~1,S=Vl,method="reml",control=list(maxiter=2000,igls.inititer=200,reltol=1e-14)),
            bigstart=mixmeta(bm~1,S=Vl,method="reml",control=list(maxiter=2000,Psifix=NULL,initPsi=diag(var(bm)[c(1,4)]),igls.inititer=0,reltol=1e-14)))
  for (n in names(g)) { f<-g[[n]]; cat(r,n,"logLik",as.numeric(logLik(f)),"mean err-free curve at 10",drop(X%*%coef(f))[1],"conv",f$converged,"\n") } }
