from mc import *
from collections import Counter
for label,src in [('est','all-estimates'),('mc','motif-windows')]:
 out=[]
 for x in read(src+'.csv'):
  if label=='mc' and (x['interval']!='16384' or x['burn']!='524288'):continue
  f=lambda k:float(x[k])
  if label=='est':
   d=dict(failure=x['failed']=='True',nonfinite=not all(math.isfinite(f(k)) for k in ('estimate','se','scaled','ess','z','lag','drift')),ESS=f('ess')<100,Z=abs(f('z'))>2,G=abs(f('scaled'))>.1)
  else:
   d=dict(countESS=f('ess')<100,tailESS=f('tail_ess')<100,rare=int(x['hits'])<10,cross=f('low')<=.05<=f('high'),undefined=not all(math.isfinite(f(k)) for k in ('ess','tail_ess','low','high')))
  why='+'.join(k for k,v in d.items() if v)
  assert int(bool(why))==int(x['flag'])
  out.append(dict(**x,reasons=why or 'pass',num=sum(d.values())))
 write('review-'+label,out)
 print(label,Counter(r['reasons'] for r in out),Counter(r['num'] for r in out))
 print({k:sum(k in r['reasons'].split('+') for r in out) for k in d})
 if label=='est':print(Counter((r['model'],r['seed']) for r in out if 'G' in r['reasons']))
