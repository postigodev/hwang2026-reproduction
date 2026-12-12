from review import *
import hashlib,zipfile
from collections import Counter
a=read("review-est.csv");b=read("review-mc.csv")
over=[]
for group,data in [('estimation',a),('simulation',b)]:
 for reason,n in Counter(x['reasons'] for x in data).items():
  over.append(dict(group=group,combination=reason,rows=n))
write('review-overlap',over)
out=[]
for m in range(4):
 for k,label in enumerate(['observed','empty','triple','cluster']):
  p=P(f'V{m}_{k}')
  if not (p/'status.txt').exists():continue
  assert 'exit=0' in (p/'status.txt').read_text()
  s=read(p/'start.csv')[0]
  v=read(p/'series.csv')
  assert len(v)==1024
  for j,layer in enumerate(['cash','material','help']):
   n=layer+'_n';assert int(s[n])==[[176,236,134],[0]*3,[528,708,402],[380]*3][k][j]
   out.append(dict(model=m,start=label,rng=812310+10*m+k,layer=layer,initial=s[n],first=v[0][n],minimum=min(int(x[n]) for x in v),maximum=max(int(x[n]) for x in v),late_mean=np.mean([float(x[n]) for x in v[512:]])))
write("review-starts",out)
print("n",len(out),"range",min(r['minimum'] for r in out),max(r['maximum'] for r in out))
for row in read('review-tails.csv'):
 if row['panel'] in ['material.help.sal','cash.sal.recip','cash.material.sal','cash.help.sal'] and row['model'] in ('0','3'):
  print(row['model'],row['panel'],row['rule'],row['hits'],round(float(row['p']),5),round(float(row['local_se']),5))
print('passed',[(x['model'],x['panel']) for x in read('review-tails.csv') if int(x['original'])*int(x['precision'])])
print('indicator precision',sum(int(x['precision']) for x in read('review-indicators.csv')))
print('nonfinite',[(r['model'],r['stat']) for r in read('review-mixing.csv') if not np.isfinite(float(r['rhat']))])
print('counts',Counter((x['model'],x['kind']) for x in read('review-mixing.csv') if int(x['flag'])))
print('M3 kin',next(x for x in read('review-mixing.csv') if x['model']=='3' and x['stat']=='T2'))
