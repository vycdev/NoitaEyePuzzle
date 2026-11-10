"""Reader-feasible support initialization helper, prepared after the stop.

This helper is deliberately NOT connected to the frozen support fitter.
Its recovery performance requires a new freeze and fresh qualification.
"""
from sp1265_common import *
import numpy as np
from scipy.optimize import linear_sum_assignment

def feasible(pool,allowed):
 n=len(allowed);pool=sorted(pool);base=(np.arange(n)+1)%n
 if any(not allowed[r,base[r]]for r in set(range(n))-set(pool)):return False
 z=np.where(allowed[np.ix_(pool,base[pool])],0.,np.inf)
 np.fill_diagonal(z,np.inf)
 try:r,c=linear_sum_assignment(z)
 except ValueError:return False
 return bool(np.isfinite(z[r,c]).all())

def select_support(scores,allowed,s):
 """Choose the best feasible top-s or one-row exchange, never an invalid mask.

For W(s)'s one blocked target column, an invalid top-s contains that target
and has no other non-reader source. Dropping the target, or adding a non-
reader source, removes the only obstruction. A best legal support is found
among these one-row exchanges. Extra arbitrary bans need a broader search.
"""
 n=len(scores);order=sorted(range(n),key=lambda r:(-float(scores[r]),r));initial=sorted(order[:s])
 if feasible(initial,allowed):return initial,dict(replaced=0,initial=initial)
 best=None;checked=0
 for leave in initial:
  for enter in order[s:]:
   pool=sorted((set(initial)-{leave})|{enter});checked+=1
   if not feasible(pool,allowed):continue
   value=sum(float(scores[r])for r in pool);item=(value,tuple(-r for r in pool),pool,leave,enter)
   if best is None or item[:2]>best[:2]:best=item
 if best is None:raise ValueError('NO_READER_FEASIBLE_ONE_EXCHANGE_SUPPORT')
 return best[2],dict(replaced=1,initial=initial,leave=best[3],enter=best[4],examined=checked)

def allowed_for(n,a,j):
 rs=[n*i//a for i in range(a)]if(n,a)!=(83,27)else list(range(0,81,3));z=np.ones((n,n));z[rs,rs[j]]=0;return z,rs

def brute_feasible(pool,allowed):
 n=len(allowed);base=[(r+1)%n for r in range(n)];pool=sorted(pool)
 if any(not allowed[r,base[r]]for r in set(range(n))-set(pool)):return False
 for images in itertools.permutations(pool):
  if all(r!=v and allowed[r,base[v]]for r,v in zip(pool,images)):return True
 return False

def main():
 clock('post_stop_legality_helper_checks');allowed,rs=allowed_for(83,27,1);pool=[0,2,3,6,9,12];column=2;assert all(not allowed[r,(column+1)%83] or r==column for r in pool);assert not feasible(pool,allowed)
 scores=np.arange(83,dtype=float)*-.001;scores[pool]+=10;fixed,witness_meta=select_support(scores,allowed,6);assert feasible(fixed,allowed)and witness_meta['replaced']==1
 rows=[]
 for n,a,s in [(4,2,2),(8,4,4),(12,6,6)]:
  for j in sorted({1,a-1}):
   allowed,readers=allowed_for(n,a,j);domains=[]
   for candidate in itertools.combinations(range(n),s):
    brute=brute_feasible(candidate,allowed);assert feasible(candidate,allowed)==brute
    if brute:domains.append(candidate)
   for seed in (1265000400000,1265000400001):
    rng=np.random.default_rng(seed+j+n);scores=rng.normal(size=n);picked,meta=select_support(scores,allowed,s);best=max(sum(scores[r]for r in q)for q in domains);assert abs(sum(scores[r]for r in picked)-best)<1e-10
   c=(readers[j]-1)%n;bad=[c]+[r for r in readers if r!=c][:s-1];assert len(bad)==s;forced=np.arange(n,dtype=float)*-.001;forced[bad]+=10;picked,meta=select_support(forced,allowed,s);assert meta['replaced']==1 and abs(sum(forced[r]for r in picked)-max(sum(forced[r]for r in q)for q in domains))<1e-10
   rows.append(dict(n=n,a=a,support=s,letter=j,support_sets=math.comb(n,s),legal_support_sets=len(domains),complete_derangement_feasibility_matches_brute=True,best_score_matches_full_support_enumeration=True,seeds=[1265000400000,1265000400001]))
 dump('LEGALITY_ANATOMY1265',dict(utc=utc(),status='PASS',frozen_fitter_failed=True,not_recovery_validation=True,zero_incoming_column_witness=dict(n=83,a=27,letter=1,support=pool,blocked_image=2,reader_sites=rs,reason='All other support rows are readers and cannot map to2; row2 cannot fix itself. Column2 therefore has no legal incoming edge.'),prepared_helper=dict(path='scripts/sp1265_legality.py',witness_repaired_support=fixed,metadata=witness_meta,connected_to_frozen_fitter=False),finite_checks=rows,exhaustive_support_sets=sum(r['support_sets']for r in rows),score_cases_per_domain=3,score_cases_total=3*len(rows),scope='Legality construction only; no fresh puzzle generated, no fitted recovery rerun, no change to the frozen solver.'))
 print('LEGALITY_HELPER_PASS',len(rows),'exhaustive support domains',sum(r['support_sets']for r in rows),flush=True)
if __name__=='__main__':main()
