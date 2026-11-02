from conditional870 import *
import itertools
import numpy as np
from scipy.stats import chisquare,binomtest,beta
def finite():
 out=[]
 for N,A,H in [(5,2,2),(7,3,3)]:
  c=Conditional(N,A,H);by=Counter()
  for state,w in c.terms:
   root,rv,nv,x,k=state;size=[A,c.B,c.NN][root]
   mult=c.q**k*(BASE-c.q)**(c.F-k)*(c.lcm//C(c.NN,k))
   by[root,k]+=w//(size*mult)
  for root in [0,1,2]:
   sizes=[A,c.B,c.NN]
   if not sizes[root]:continue
   pools=[[],[],[]];pools[root]=[0];sizes[root]-=1;v=iter(range(1,N))
   for typ in range(3):pools[typ]+=list(itertools.islice(v,sizes[typ]))
   R=set(pools[0]);F=R|set(pools[1]);actual=Counter()
   for S in itertools.permutations(range(N)):
    z=dict(S=S,read=list(R),regionF=list(F))
    if condition(z,H):actual[sum(S[p] not in F for p in F)]+=1
   assert actual==Counter({k:by[root,k] for k in range(c.F+1) if by[root,k]}),(N,root,actual,by)
  out.append(dict(N=N,A=A,H=H,all_permutations=True,exact_counts_agree=True))
 return out
def run():
 checkpoint('law_validation_before');out=finite();trials=[]
 for N,A,H in [(23,7,4),(41,13,7)]:
  c=Conditional(N,A,H);rng=random.Random(870003000+N)
  gen=[c.draw(rng)['state'] for _ in range(4096)]
  p=G/f'rejection{N}.json';log=G/f'rejection{N}.log'
  with p.open('w') as f,log.open('w') as e:
   subprocess.run([str(G/'rejection870'),str(N),str(A),str(H),'2048',str(870004000+N)],stdout=f,stderr=e,check=True,timeout=170)
  rej=read(p);meta=read(log);assert len(rej)>=512,meta
  expected=float(c.prob);ci=beta.interval(.95,meta['accepted']+.5,meta['draws']-meta['accepted']+.5)
  ps={}
  for j,name in enumerate(['root_type','R_visited','N_visited','F_to_N','crossings']):
   ca=Counter(z[j] for z in gen);cb=Counter(z[j] for z in rej)
   from scipy.stats import chi2_contingency
   bins=sorted(ca.keys()|cb.keys());table=np.array([[ca[b] for b in bins],[cb[b] for b in bins]])
   # Pool rare columns, keeping the grouping independent of direction.
   common=table.sum(axis=0)>=20;small=table[:,~common].sum(axis=1).reshape(2,1);tt=table[:,common]
   if small.sum():tt=np.concatenate([tt,small],axis=1)
   ps[name]=float(chi2_contingency(tt,correction=False).pvalue) if tt.shape[1]>1 else 1.
  ratep=binomtest(meta['accepted'],meta['draws'],expected).pvalue
  assert min(ps.values())>.0001 and ratep>.0001,(N,ps,ratep)
  trials.append(dict(N=N,A=A,H=H,constructive=4096,rejection=meta,probability_exact=expected,rate_p=ratep,marginal_p=ps,interval95=list(ci),all_pass=True))
 write(D/'SAMPLER_VALIDATION.json',dict(passed=True,finite=out,rejection_comparison=trials,scope='Scaled H at smaller N; same uniform-shuffle and TC109 crossing law; integer-weight constructive choices; no deterministic seed-image equivalence claim.'));checkpoint('law_validation_complete')
if __name__=='__main__':run()
