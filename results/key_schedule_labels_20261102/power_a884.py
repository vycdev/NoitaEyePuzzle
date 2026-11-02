from parta884 import *
import numpy as np
def arrays(rs):
 out={}
 for a in ARMS:
  for text in TEXTS:
   for null in ('','_NULL'):
    name=a+'_'+text+null;rr=sorted((r for r in rs if r['id']==name),key=lambda r:r['index'])
    if rr:out[name]=np.array([[r['LATE5'],r['CMm5'],r['R']]for r in rr],float)
 return out
def power():
 clock('a_power_before');rs=list(lines(G/'a_pilot/rows.jsonl'));data=arrays(rs);rng=np.random.default_rng(884190000);reps=2000;n=1024;nn=512
 # Vectorized CP boundary lookup preserves two-sample reference uncertainty.
 upper=np.array([beta.ppf(.999,k+1,n-k)if k<n else 1 for k in range(n+1)]);lower=np.array([beta.ppf(.001,k,n-k+1)if k else 0 for k in range(n+1)])
 powers={};label_counts={}
 for target,candidate in [('ONE_ROW_HOLDS','CL1'),('RECIPE_HOLDS','CONJ'),('CLASSES_HOLD','CL3'),('ROWS_NEEDED',None)]:
  counts=collections.Counter()
  for rep in range(reps):
   groups={};pairs={};bounds={}
   for text in TEXTS:
    ix=np.empty(n,dtype=int)
    for parity in (0,1):ix[parity::2]=2*rng.integers(0,64,n//2)+parity
    ref=data['REF_'+text][ix];refcounts=np.sum(ref[:,:2],axis=0).astype(int)
    groups['REF_'+text+'/all']=dict(n=n,events=dict(zip(('LATE5','CMm5'),map(int,refcounts))),median=dict(R=float(np.median(ref[:,2]))))
    for a in ARMS[1:]:
     name=a+'_'+text
     if a==candidate or(target=='ROWS_NEEDED'and a!='SEED'):
      cell=ref.copy();cell[:,:2]*=rng.binomial(1,.5,size=(n,1))
     else:cell=data[name][ix].copy()
     ni=np.empty(nn,dtype=int)
     for parity in (0,1):ni[parity::2]=2*rng.integers(0,32,nn//2)+parity
     null=data[name+'_NULL'][ni];cc=cell[:nn,0]>0;nc=null[:,0]>0;w=int(np.sum(cc&~nc));l=int(np.sum(nc&~cc))
     ev=np.sum(cell[:,:2],axis=0).astype(int);groups[name+'/all']=dict(n=n,events=dict(zip(('LATE5','CMm5'),map(int,ev))),median=dict(R=float(np.median(cell[:,2]))))
     pairs[name]=dict(n=nn,p=signp(w,l));bounds[name]=dict(p=.001 if upper[ev[0]]<.5*lower[refcounts[0]]else 1.,reference='two_sample')
   counts[decide(dict(groups=groups,pairs=pairs,bounds=bounds))]+=1
  powers[target]=counts[target]/reps;label_counts[target]=dict(counts)
  print('POWER',target,powers[target],flush=True)
 passed=all(v>=.8 for v in powers.values());z=dict(passed=passed,powers=powers,labels=label_counts,reps=reps,n=n,null_n=nn,alternative='literal half-REF event tuples; one shared random REF draw per replicate; measured non-target cells/nulls; entire precedence rule',boundary_cannot_be_cured_by_n=True,main_started=False,candidate_label=None if passed else'UNPOWERED')
 write(D/'A_POWER.json',z);checkpoint('a_pilot_complete',powered=passed,powers=powers,label=z['candidate_label'])
if __name__=='__main__':power()
