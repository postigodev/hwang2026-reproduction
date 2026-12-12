from review import *
from collections import defaultdict
import re
def summary():
 late=[];sensitivity=[]
 for m in range(4):
  paths=[P(f"V{m}_{k}/series.csv") for k in range(4)]
  if not all(p.exists() for p in paths):continue
  names=next(csv.reader(paths[0].open()))
  z=np.array([np.loadtxt(p,delimiter=",",skiprows=1) for p in paths])
  for j,key in enumerate(names):
   x=z[:,512:,j]
   r,f,mx=diagnose(x)
   late.append(dict(model=m,stat=key,late_rhat=mx,mean_range=np.ptp(x.mean(1)),**dict(zip(['observed','empty','random','cluster'],x.mean(1)))))
  for j,p in enumerate(read('panels.csv')):
   x=z[:,:,23+j]
   for k,y in events(x,int(p['observed'])).items():
    sensitivity.append(dict(model=m,panel=p['panel'],event=k,**{f'se{b}':measure(y,b)['mcse'] for b in (32,64,128,256)}))
 write("review-late",late);write("review-batches",sensitivity)
 for m in range(4):
  b=[x for x in late if x["model"]==m]
  if not b:continue
  print("late",m,sum(x['late_rhat']>1.01 for x in b[:23]),round(b[1]['late_rhat'],3),[round(b[1][k],1) for k in ('observed','empty','random','cluster')])
  tails=[x for x in read("review-tails.csv") if x['model']==str(m) and x['original']=='1']
  print("precision",sum(int(x['precision']) for x in tails))
  for x in tails:
   if x['panel'] in ('cash.sal.recip','material.help.sal','cash.help.sal','cash.material.sal'):
    print(x['panel'],*[round(float(x[k]),4) for k in ['p','local_se','min_chain_p','max_chain_p']])
if __name__=="__main__":summary()
