from osf999_common import *
from osf999_laws import successors,free_r
from osf999_free_exact import exact
def main():
 rows=[]
 for i in range(24):
  rng=random.Random(999000200+i);allowed=[rng.sample(range(5),2)for _ in range(5)];row=[];x=0
  for t in range(40):x=rng.choice(allowed[x]);row.append(x)
  ct=[row];suc=successors(ct);active=[x for x in range(5)if suc[x]];best=None;count=0
  for r in range(1,6):
   for vals in itertools.product(range(r),repeat=len(active)):
    if set(vals)!=set(range(r)):continue
    unions=[set()for _ in range(r)]
    for x,j in zip(active,vals):unions[j]|=suc[x]
    if all(len(u)<=2 for u in unions):best=r;count+=1
   if best is not None:break
  cp=free_r(ct,2,5,seed=999000300+i);z=exact(ct,2,'positive'+str(i),10);assert cp['minimum']==z['minimum']==best,(i,cp,z,best)
  rows.append(dict(index=i,seed=999000200+i,minimum=best,labelled_optima=count,cp=cp['minimum'],class_census=z))
 write(R/'FREE_EXACT_POSITIVE_CONTROLS999.json',dict(label='PASS',rows=rows,positive_cases=len(rows),existing_negative_cases=8))
 print(canon(dict(positive=len(rows),minima=collections.Counter(z['minimum']for z in rows))))
if __name__=='__main__':stage('stage1_partition_positive_controls',main)
