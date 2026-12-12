from mc import *
from statistics import NormalDist
from functools import lru_cache
from collections import Counter
N=NormalDist()
@lru_cache(None)
def score(a,n):return N.inv_cdf((a-0.375)/(n+0.25))
def rank(x):
 u,i,c=np.unique(x.ravel(),return_inverse=True,return_counts=True)
 r=c.cumsum()-(c-1)/2
 return np.array([score(v,x.size) for v in r])[i].reshape(x.shape)
def rh(x):
 z=rank(x.reshape(8,-1))
 w=z.var(1,ddof=1).mean()
 if w==0:return np.nan if np.ptp(z)==0 else np.inf
 return np.sqrt(1-1/z.shape[1]+z.mean(1).var(ddof=1)/w)
def diagnose(x):
 r=rh(x);f=rh(abs(x-np.median(x)))
 return r,f,max(r,f) if np.isfinite(f) else (r if np.isnan(f) else f)
def measure(x,batch):
 x=x.astype(float)
 q=x.mean()
 bm=x.reshape(len(x),-1,batch).mean(2)
 bse=np.sqrt(bm.var(1,ddof=1).mean()/bm.size)
 between=x.mean(1).std(ddof=1)/np.sqrt(len(x))
 se=max(bse,between)
 ess=x.var(ddof=1)/se**2 if se>0 and 0<q<1 else np.nan
 return dict(rate=q,hits=int(x.sum()),misses=int(x.size-x.sum()),batch_se=bse,between_se=between,mcse=se if np.isfinite(ess) else np.nan,ess=ess)
def events(x,o):
 return dict(lt=x<o,gt=x>o,le=x<=o,ge=x>=o)
def valid(d):return d['mcse']<=.005 and d['ess']>=400 and min(d['hits'],d['misses'])>=20
def study():
 panels=read('panels.csv');mix=[];tails=[];eff=[];detail=[];sums=[];hist=[]
 for m in range(4):
  paths=[P(f'V{m}_{k}/series.csv') for k in range(4)]
  if not all(p.exists() for p in paths):continue
  names=next(csv.reader(paths[0].open()))
  z=np.array([np.loadtxt(p,delimiter=',',skiprows=1) for p in paths])
  assert z.shape==(4,1024,68) and np.isfinite(z).all()
  for j,key in enumerate(names):
   x=z[:,:,j]
   r,f,mx=diagnose(x)
   typ='model' if j<23 else 'motif' if j<50 else 'structure'
   mix.append(dict(model=m,stat=key,kind=typ,rank=r,fold=f,rhat=mx,flag=int(not mx<=1.01),**dict(zip(['observed','empty','random','cluster'],x.mean(1))),min_value=x.min(),max_value=x.max()))
   for k in range(4):
    detail.append(dict(model=m,start=k,stat=key,first=x[k,0],early=x[k,:256].mean(),late=x[k,-256:].mean(),last=x[k,-1],sd=x[k].std(ddof=1)))
  for j,p in enumerate(panels):
   key=p['panel'];o=int(p['observed']);x=z[:,:,23+j];assert names[23+j]==key
   dct={}
   for event,y in events(x,o).items():
    d=measure(y,64);h=rh(y.astype(float))
    dct[event]=d
    tails.append(dict(model=m,panel=key,event=event,**d,indicator_rhat=h,precision=int(valid(d)),mix=int(h<=1.01)))
   for rule,lo,hi in [('strict','lt','gt'),('inclusive','le','ge')]:
    ev=min([lo,hi],key=lambda k:dct[k]['rate']);d=dct[ev]
    chainp=np.minimum(1,2*np.minimum(events(x,o)[lo].mean(1),events(x,o)[hi].mean(1)))
    sums.append(dict(model=m,panel=key,rule=rule,original=int(key.endswith('.recip')==(rule=='inclusive')),obs=o,mean=x.mean(),ties=int((x==o).sum()),p=min(1,2*d['rate']),selected=ev,hits=d['hits'],local_se=2*d['mcse'],precision=int(valid(d)),min_chain_p=min(chainp),max_chain_p=max(chainp),**dict(zip(['observed','empty','random','cluster'],chainp))))
   ev=min(['le','ge'] if key.endswith('.recip') else ['lt','gt'],key=lambda k:dct[k]['rate'])
   for length in [512,1024]:
    for stride in [1,2,4]:
     sub=x[:,stride-1:length:stride];ind=events(sub,o)[ev];d=measure(ind,64//stride)
     proposals=4*(524288+(length-1)*4096)
     batches=sub.reshape(4,-1,64//stride).mean(2)
     var=max(batches.var(1,ddof=1).mean()/batches.size,sub.mean(1).var(ddof=1)/4)
     count_ess=sub.var(ddof=1)/var if var>0 else np.nan
     eff.append(dict(model=m,panel=key,event=ev,base_length=length,interval=stride*4096,per_chain=sub.shape[1],proposals=proposals,tail_ess=d['ess'],tail_per_million=d['ess']*1e6/proposals,count_ess=count_ess,count_per_million=count_ess*1e6/proposals))
 for name,rows in [('mixing',mix),('start-drift',detail),('indicators',tails),('tails',sums),('efficiency',eff)]:write('review-'+name,rows)
 for m in range(4):
  for typ in ['model','structure','motif']:
   b=[x for x in mix if x['model']==m and x['kind']==typ]
   if b:print(m,typ,sum(x['flag'] for x in b),sorted([(round(x['rhat'],3),x['stat']) for x in b],reverse=True)[:3])
 for n in [512,1024]:
  for i in [4096,8192,16384]:
   b=[x for x in eff if x['interval']==i and x['base_length']==n]
   if b:print(n,i,*[round(np.nanmedian([x[k] for x in b]),2) for k in ['tail_per_million','count_per_million','tail_ess']])
if __name__=='__main__':study()
