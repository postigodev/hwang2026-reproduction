import numpy as np,csv,math
from pathlib import Path as P
def write(name,rows):
 if not rows:return
 with open(name+".csv","w",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def read(p):
 with open(p) as f:return list(csv.DictReader(f))
def metrics(x):
 x=x.astype(float)
 batches=x.reshape(16,16).mean(1)
 se=batches.std(ddof=1)/4
 ess=x.var(ddof=1)/se**2 if se>0 and np.ptp(x)>0 else np.nan
 return se,ess
def simulations():
 panels=read("panels.csv")
 results=[];density=[]
 for file in sorted(P().glob("S*/draws.csv")):
  m,s,r=file.parent.name.split("_");m=int(m[1])
  a=np.loadtxt(file,delimiter=",",skiprows=1)
  assert a.shape==(1117,30)
  assert next(csv.reader(file.open()))[:27]==[p["panel"] for p in panels]
  for start in (0,96):
   for step in (1,4):
    prefix=dict(model=m,seed=int(s),rep=int(r),burn=131072+4096*start,interval=step*4096)
    y=a[start::step][:256]
    for layer,x,n in zip(["cash","material","help"],y[:,27:].T,[176,236,134]):
     density.append(dict(**prefix,layer=layer,observed=n,minimum=x.min(),maximum=x.max(),mean=x.mean(),flag=int(x.min()==0 or x.max()>.95*6006 or not .5*n<=x.mean()<=2*n)))
    for p,x in zip(panels,y.T):
     name=p["panel"];o=int(p["observed"]);within=name.endswith(".recip")
     l=int((x<o).sum());g=int((x>o).sum());t=256-l-g
     left=l<=g
     indicator=((x<=o if left else x>=o) if within else (x<o if left else x>o))
     se,ess=metrics(x);tse,te=metrics(indicator)
     raw=2*indicator.mean();hits=int(indicator.sum())
     low=max(0,raw-3.92*tse);high=min(1,raw+3.92*tse)
     if not np.isfinite(te):low=high=np.nan
     q=np.quantile(x,[.025,.5,.975])
     lag=np.corrcoef(x[:-1],x[1:])[0,1] if np.ptp(x)>0 else np.nan
     results.append(dict(**prefix,panel=name,observed=o,mean=x.mean(),sd=x.std(ddof=1),q025=q[0],median=q[1],q975=q[2],lag1=lag,ess=ess,mean_mcse=se,less=l,ties=t,greater=g,strict=min(1,2*min(l,g)/256),inclusive=min(1,2*(min(l,g)+t)/256),p=min(1,raw),hits=hits,tail_ess=te,tail_mcse=2*tse if np.isfinite(te) else np.nan,low=low,high=high,flag=int(not (hits>=10 and te>=100 and ess>=100 and (low>.05 or high<.05)))))
 write("motif-windows",results);write("layer-checks",density)
 def med(a,k):return np.median([x[k] for x in a])
 summary=[];sensitivity=[]
 for panel in panels:
  name=panel["panel"]
  for model in range(4):
   a=[x for x in results if x["panel"]==name and x["model"]==model]
   b=[x for x in a if x["burn"]==524288 and x["interval"]==16384]
   if not b:continue
   summary.append(dict(model=model,panel=name,observed=panel["observed"],runs=len(b),mean_min=min(x["mean"] for x in b),mean_max=max(x["mean"] for x in b),median_mean=med(b,"mean"),min_p=min(x["p"] for x in b),max_p=max(x["p"] for x in b),flags=sum(x["flag"] for x in b),median_ess=med(b,"ess"),median_lag=med(b,"lag1")))
   for change,fixed in [("burn","interval"),("interval","burn")]:
    for value in sorted(set(x[fixed] for x in a)):
     low,high=[sorted([x for x in a if x[fixed]==value and x[change]==v],key=lambda x:(x["seed"],x["rep"])) for v in sorted(set(x[change] for x in a))]
     def delta(k):return [h[k]-l[k] for l,h in zip(low,high)]
     sensitivity.append(dict(model=model,panel=name,change=change,fixed=fixed,value=value,n=len(low),median_delta_p=np.median(delta("p")),max_abs_delta_p=max(map(abs,delta("p"))),median_delta_mean=np.median(delta("mean")),median_delta_ess=np.median(delta("ess")),crossings=sum((l["p"]<=.05)!=(h["p"]<=.05) for l,h in zip(low,high))))
 write("motif-primary",summary);write("controlled-comparisons",sensitivity)
if __name__=="__main__":simulations()
