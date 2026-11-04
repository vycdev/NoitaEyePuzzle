from osf999_common import *
from osf999_laws import *
from osf999_source import prepare
def plant(pt,m,A,seed,h=1):
 rng=random.Random(seed);E=[]
 for s in range(m['r']):
  labels=rng.sample(range(83),min(83,A*h))
  # h=1 is an arbitrary injective row. Fallback balanced homophone quotas
  # use h<=floor(83/A), with uniform public-choice-rule homophone selection.
  assert A*h<=83
  E.append([labels[a*h:(a+1)*h]for a in range(A)])
 ct=[];hist=[0]*m['k']
 for row in pt:
  if m['reset']:hist=[0]*m['k']
  body=[]
  for t,a in enumerate(row):
   s=state(m,hist,t);c=E[s][a][rng.randrange(h)if h>1 else 0];body.append(c);hist=(hist+[c])[-m['k']:]
  ct.append(body)
 return ct,E
def supplied(ct,m,E):
 ss=states(ct,m);D=[{c:a for a,ls in enumerate(row)for c in ls}for row in E]
 return[[D[s][c]for s,c in zip(z,row)]for row,z in zip(ct,ss)]
def source(A,seed,bid=None):return prepare('A'+str(A),bid or(4980 if A==27 else 11940),seed)
def tiny():
 rr=[]
 for i in range(8):
  rng=random.Random(999000100+i);ct=[[rng.randrange(4)for _ in range(12)]];A=2
  suc=successors(ct);active=[i for i in range(4)if suc[i]]
  if max(map(len,suc))>A:
   z=free_r(ct,A,2);assert z['label']=='NO_FINITE_R';rr.append(dict(index=i,label='NO_FINITE_R'));continue
  best=None;count=0
  for r in range(1,len(active)+1):
   for vals in itertools.product(range(r),repeat=len(active)):
    if set(vals)!=set(range(r)):continue
    bins=[set()for _ in range(r)]
    for x,j in zip(active,vals):bins[j]|=suc[x]
    if all(len(b)<=A for b in bins):count+=1;best=r
   if best is not None:break
  z=free_r(ct,A,3);assert z['minimum']==best,(z,best);rr.append(dict(index=i,minimum=best,labelled_solutions=count,cp=z['minimum']))
 return rr
def main():
 maps=menu();truth=[];controls=[];nullrows=[];tinyrows=tiny()
 for A in[27,30]:
  for j,m in enumerate(maps):
   for i in range(2):
    src=source(A,999010000+1000*(A-27)+j*2+i);ct,E=plant(src['plaintext'],m,A,999020000+j*2+i+1000*(A-27));assert supplied(ct,m,E)==src['plaintext']
    cap=capacity(ct,m,A);assert cap['label']=='CAPACITY_HOLDS'
    # Copy constraint theorem truth retention only where source supplies copies.
    cp=copy_consistency(ct,m,src['pairs'],A);assert cp['label']=='COPY_CONSISTENT_NECESSARY_ONLY',cp
    truth.append(dict(A=A,map=m['id'],seed=999020000+j*2+i+1000*(A-27),maximum=cap['maximum'],copy=cp['label'],reencryption=True))
 from osf999_legacy_models import encode
 from osf999_leading944 import physical
 from osf999_nulls import null904
 from osf999_nullcert import certificate
 for i in range(32):
  A=27 if i%2==0 else 30;src=source(A,999040000+i);rng=random.Random(999050000+i)
  old=encode([0,1,7,8][i%4]if A==27 else[3,4,9][i%3],rng.randrange(82*83*83),src['plaintext'])
  lead=physical(src['plaintext'],dict(A=A,w=[rng.randrange(A)for _ in range(6)],mul=rng.randrange(1,83),off=rng.randrange(83)),'T1'if A==27 else'H2')
  for cohort,ct in [('996_arithmetic',old),('944_leading',lead)]:
   controls.append(dict(cohort=cohort,index=i,A=A,capacity_holds=[m['id']for m in maps if capacity(ct,m,A)['label']=='CAPACITY_HOLDS'],copy_holds=[m['id']for m in maps if copy_consistency(ct,m,src['pairs'],A)['label']=='COPY_CONSISTENT_NECESSARY_ONLY']))
  if i<16:
   seed=999900000+4*(i//4)+i%4
   null,prod=null904(old,seed,extra_pairs=src['pairs'])
   if null is None:nullrows.append(dict(index=i,label='NULL_BUILD_BLOCKED',production=prod));continue
   cert=certificate(old,null,prod['permutation'],extra_pairs=src['pairs'])
   assert cert['label']=='NULL_CERTIFIED',cert
   write(G/'inputs'/f'law_null_{i}.json',dict(ciphertext=null))
   nr=dict(index=i,seed=seed,label=cert['label'],certificate=cert,capacity_holds={str(a):[m['id']for m in maps if capacity(null,m,a)['label']=='CAPACITY_HOLDS']for a in[27,30]},free={})
   for a in[27,30]:nr['free'][str(a)]=free_r(null,a,20,seed=999030000+i)
   nullrows.append(nr);write(R/'POWER_PROGRESS999.json',dict(truth_cases=len(truth),controls=controls,nulls=nullrows))
   clock('law_power_null',index=i,free={a:{k:v for k,v in z.items()if k in['label','minimum','lower_bound','upper_bound']}for a,z in nr['free'].items()})
 summary={cohort:{str(A):{m['id']:sum(m['id']in z['capacity_holds']for z in controls if z['cohort']==cohort and z['A']==A)for m in maps}for A in[27,30]}for cohort in['996_arithmetic','944_leading']}
 write(R/'CONTROLS999.json',dict(truth_retention=dict(passed=len(truth),total=232,percentage=100),truth=truth,tiny_exhaustive=tinyrows,controls=controls,summary=summary,nulls=nullrows,nulls_certified=sum(z['label']=='NULL_CERTIFIED'for z in nullrows)))
 write(R/'FREE_R999.json',dict(nulls=[dict(index=z['index'],seed=z['seed'],free=z.get('free'),label=z['label'])for z in nullrows],eye=None))
 print(canon(dict(truth=len(truth),controls=len(controls),nulls=len(nullrows))))
if __name__=='__main__':stage('stage1_power',main)
