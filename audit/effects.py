from mc import *
import itertools
raw=[]
for p in sorted(P().glob("M*/terms.csv")):
 for row in read(p):
  m,s=row["run"].split("_")
  x=dict(model=int(m[1]),seed=int(s),term=row["term"].replace("distance_by_id","distance").replace("kinship_by_id","kin_network"),failed=row["failed"]!="FALSE")
  for k in ("j","estimate","se","gradient","scaled","ess","z","lag","draws","iterations","step","drift"):
   x[k]=float(row[k]) if row[k]!="NA" else np.nan
  x["flag"]=int(x["failed"] or not all(np.isfinite(x[k]) for k in ("estimate","se","scaled","ess","z","lag","drift")) or x["ess"]<100 or abs(x["z"])>2 or abs(x["scaled"])>.1)
  raw.append(x)
write("all-estimates",raw)
archive=read("coefficient-comparison.csv")
comparisons=[];stability=[];contrasts=[]
for j,row in enumerate(archive,1):
 t=row["term"]
 a=[x for x in raw if x["j"]==j]
 assert all(x["term"]==t for x in a)
 for m in range(4):
  b=[x for x in a if x["model"]==m]
  if not b:continue
  vals=[x["estimate"] for x in b];se=np.median([x["se"] for x in b])
  stability.append(dict(model=m,term=t,n=len(b),minimum=min(vals),median=np.median(vals),maximum=max(vals),median_se=se,spread_se=np.ptp(vals)/se,flags=sum(x["flag"] for x in b),min_ess=min(x["ess"] for x in b),max_abs_z=max(abs(x["z"]) for x in b),max_abs_scaled=max(abs(x["scaled"]) for x in b)))
  for x in b:
   if m in [0,3] and x["seed"]==890716:
    old=float(row[("released" if m==0 else "aligned")+"_estimate"])
    comparisons.append(dict(model=m,term=t,archive=old,fresh=x["estimate"],delta=x["estimate"]-old))
 for seed in sorted(set(x["seed"] for x in a)):
  b=sorted([x for x in a if x["seed"]==seed],key=lambda x:x["model"])
  if len(b)!=4:continue
  w,x,y,z=[r["estimate"] for r in b]
  contrasts.append(dict(term=t,seed=seed,D_at_K0=x-w,D_at_K1=z-y,K_at_D0=y-w,K_at_D1=z-x,interaction=z-y-x+w,joint=z-w))
write("archive-check",comparisons);write("stability",stability);write("factorial",contrasts)
for x in stability[:8]:print(x)
print(len(comparisons),max(abs(x["delta"]) for x in comparisons))
