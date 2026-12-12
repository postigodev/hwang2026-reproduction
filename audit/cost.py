from review import *
e=read("review-efficiency.csv")
out=[]
for n in [512,1024]:
 for stride in [4096,8192,16384]:
  b=[x for x in e if int(x["interval"])==stride and int(x["base_length"])==n]
  assert len(b)==108
  d={k:np.nanmedian([float(r[k]) for r in b]) for k in ("tail_ess","count_ess","tail_per_million","count_per_million")}
  out.append(dict(base=n,interval=stride,draws_per_chain=b[0]['per_chain'],cost=int(b[0]['proposals']),**d))
write("review-cost",out)
for x in out:print([round(v,3) if type(v)!=str else v for v in x.values()])
for group in ('model','motif','structure'):
 print(group)
 for m in range(4):
  b=[x for x in read('review-mixing.csv') if x['kind']==group and int(x['model'])==m]
  print(m,sum(int(x['flag']) for x in b),max(float(x['rhat']) for x in b))
print([r for r in read('review-tails.csv') if r['precision']=='1' and r['original']=='1'])
