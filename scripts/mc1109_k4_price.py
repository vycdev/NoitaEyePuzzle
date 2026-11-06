"""Synthetic-only diagnostic price of four-card common-word reachability.

This does not test null power, change the frozen checker, or grade a family.
"""
from mc1109_models import *
import numpy as np,math

def main():
 clock('k4_price_before');m=next(m for m in read(R/'MEMBERS1109.json')if m['family']=='LACED_SHUTTLE');n=m['n'];shape=(n,)*4;tick=time.perf_counter();S=np.zeros(shape,dtype=np.bool_)
 for word in itertools.product(range(2),repeat=3):
  deck=list(range(n));choices=[]
  for t in range(4):
   choices.append([deck[m['bank'][a]]for a in range(m['A'])if t==3 or a%2==word[t]])
   if t<3:deck=[deck[s]for s in m['actions'][word[t]]]
  S[np.ix_(*choices)]=True
 ix=np.nonzero(S);codes=np.zeros(len(ix[0]),dtype=np.uint8)
 for bit,(i,j)in enumerate(itertools.combinations(range(4),2)):codes|=(ix[i]==ix[j]).astype(np.uint8)<<bit
 present=list(map(int,np.unique(codes)));targets={}
 for v in itertools.product(range(4),repeat=4):
  if v!=tuple(pattern(v)):continue
  code=sum((v[i]==v[j])<<bit for bit,(i,j)in enumerate(itertools.combinations(range(4),2)))
  if code in present:targets[code]=math.prod(range(n-len(set(v))+1,n+1))
 del ix,codes
 target=sum(targets.values());invs=[np.argsort(u)for u in m['actions']];rows=[];saturation=None
 for s in range(41):
  count=int(np.count_nonzero(S));rows.append(dict(prefix_clock=s,reachable_tuples=count,seconds=time.perf_counter()-tick));print(json.dumps(rows[-1]),flush=True)
  if count==target:saturation=s;break
  if s==40:break
  S=S[np.ix_(*([invs[0]]*4))]|S[np.ix_(*([invs[1]]*4))]
 out=dict(status='DIAGNOSTIC_ONLY',model=m['name'],observations='Four consecutive clocks',exact_dense_states=n**4,dense_boolean_bytes=n**4,packed_bits_bytes=(n**4+7)//8,present_equality_codes=present,target_tuples=target,saturation=saturation,rows=rows,total_seconds=time.perf_counter()-tick,threads=1,meaning='Exact common-word reachability of this one four-observation template; no powered null claim. Next untested order is k4, not a promise it suffices. Full k3 already has every body triple, so widening its window cannot improve the frozen test.')
 write(R/'K4_PRICE1109.json',out);clock('k4_price_complete',seconds=out['total_seconds'],saturation=saturation)
if __name__=='__main__':main()
