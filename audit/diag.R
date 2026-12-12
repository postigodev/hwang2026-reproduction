options(warn=1)
suppressPackageStartupMessages(library(ergm.multi))
paths=Sys.glob("M*/fit.rds")
pdf("estimation-traces.pdf",width=12,height=10)
for(file in paths){
  path=dirname(file)
  fit=readRDS(file)
  x=fit$sample[[1]]
  stopifnot(ncol(x)==23,length(fit$gradient)==23)
  sdv=apply(x,2,sd)
  out=data.frame(run=path,j=1:23,term=names(coef(fit)),estimate=coef(fit),se=sqrt(diag(vcov(fit))),
    gradient=fit$gradient,scaled=fit$gradient/sdv,ess=as.numeric(coda::effectiveSize(x)),
    z=as.numeric(coda::geweke.diag(x)$z),lag=as.numeric(coda::autocorr.diag(x,lags=1)),
    draws=nrow(x),iterations=fit$iterations,failed=fit$failure,step=tail(fit$steplen.hist,1),
    drift=(colMeans(tail(x,floor(nrow(x)/4)))-colMeans(head(x,floor(nrow(x)/4))))/sdv)
  write.csv(out,file.path(path,"terms.csv"),row.names=FALSE)
  par(mfrow=c(6,4),mar=c(2,3,2,1))
  for(j in 1:23){
    plot(as.numeric(x[,j]),type="l",col="grey50",main=paste(path,j),xlab="",ylab="")
    lines(stats::filter(as.numeric(x[,j]),rep(1/100,100)),col="navy",lwd=2)
  }
  plot.new()
}
dev.off()
