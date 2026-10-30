#!/usr/bin/env python3
"""Post-seal checks of 522 formulas and generic toy, preserving chronology."""
import json,math,itertools,collections
from fractions import Fraction
from pathlib import Path
R=Path(__file__).resolve().parent
D=json.loads((R/'HISTORICAL_FINAL.json').read_text());S=json.loads((R/'SUMMARY_FINAL.json').read_text());B=json.loads((R/'BOUNDS_FINAL.json').read_text());old=D['result522']; errs=[];mx=0
def check(label,x,y):
 global mx
 diff=abs(float(x)-float(y));mx=max(mx,diff)
 if diff>1e-11:errs.append([label,x,y,diff])
for name,c in S['cells'].items():
 oldc=old['cells'][name]
 for j,k in enumerate(('Z','late','D')):
  check(name+' observed '+k,c['observed'][j],oldc['balanced'][k]);check(name+' expected '+k,c['expectation'][j],oldc['balanced']['expected_'+k])
  for lang in ('en','fi'):
   check(name+' '+lang+' observed '+k,c['language'][lang]['observed'][j],oldc['strata'][lang][k]);check(name+' '+lang+' expected '+k,c['language'][lang]['expectation'][j],oldc['strata'][lang]['expected_'+k])
 for i in range(3):
  for j in range(3):
   check(name+' pooled cov',c['pooled_covariance'][i][j],oldc['observed_covariance_Z_late_D_sample'][i][j])
   for lang in ('en','fi'):check(name+' stratum cov',c['language'][lang]['covariance'][i][j],oldc['stratum_covariance'][lang][i][j])
check('mean',S['cells']['K0_natural']['expectation'][0],old['empirical_plan_mean']);check('gap',S['gap'],old['empirical_plan_gap'])
ns=[8,16,32,64,128,256,512,1024];gaps=[.01,.02,.04,S['gap']];newrows=[]
for idx,g in enumerate(gaps):
 n=2*math.ceil((2*math.log(40)/(g*g))/2);v=[math.exp(-nn*g*g/2) for nn in ns];oldrow=old['bounds']['gaps'][idx]
 check('gap',g,oldrow['gap']);check('required n',n,oldrow['n'])
 for nn,x,y in zip(ns,v,oldrow['at_n']):check('midpoint bound '+str(nn),x,y)
 newrows.append(dict(gap=g,even_n=n,midpoint_error_bound=dict(zip(map(str,ns),v))))
for i,n in enumerate(ns):
 # 522 gives a one-sided 97.5% bound; ours gives a two-sided 97.5% interval.
 check('one-sided Z '+str(n),math.sqrt(math.log(40)/(2*n)),old['bounds']['precision_975_one_sided'][i]);check('one-sided D '+str(n),2*math.sqrt(math.log(40)/(2*n)),old['bounds']['D_precision_975_one_sided'][i])
# Exhaust 522 generic 3-site physical model from its declared inputs.
U=[[1,2,0],[2,0,1],[1,0,2]];read=[0,1,2];paths=[]
for start in itertools.permutations(range(3)):
 for suffix in itertools.product(range(3),repeat=2):
  out=[]
  for first in start:
   deck=list(range(3));seq=[]
   for letter in (first,*suffix):seq.append(deck[read[letter]]);deck=[deck[u] for u in U[letter]]
   out.append(seq)
  paths.append(tuple(int(out[i][t]==out[j][t]) for i,j in itertools.combinations(range(3),2) for t in (1,2)))
N=len(paths);h=collections.Counter(map(sum,paths));means=[Fraction(sum(x[i] for x in paths),N) for i in range(6)];cov=[[Fraction(sum(x[i]*x[j] for x in paths),N)-means[i]*means[j] for j in range(6)] for i in range(6)];dist=collections.Counter({0:1})
for _ in range(150):
 new=collections.Counter()
 for x,p in dist.items():
  for k,v in h.items():new[x+k]+=p*v
 dist=new
cutoff=100;miss=Fraction(sum(v for x,v in dist.items() if x<=cutoff),54**150);wrong=sum(Fraction(math.comb(900,k))*Fraction(2,9)**k*Fraction(7,9)**(900-k) for k in range(cutoff+1));toy=D['toy522'];assert {str(k):v for k,v in h.items()}==toy['hit_histogram'];assert [[str(x) for x in row] for row in cov]==toy['tick_covariance'];check('toy exact convolution',float(miss),toy['exact_group_miss']);check('toy iid convolution',float(wrong),toy['wrong_iid_tick_miss']);viol=[(a,b) for a in range(3) for b in range(3) if U[a][read[b]]==read[a]];assert len(viol)==3
result=dict(errors=errs,max_numeric_error=mx,formula_tables=newrows,comparison='522 one-sided precision and our two-sided precision have different alpha allocations; both formulas checked',generic_toy=dict(paths=N,histogram=dict(h),covariance=[[str(x) for x in row] for row in cov],n=150,threshold_cutoff=cutoff,exact_group_miss=float(miss),wrong_iid_tick_miss=float(wrong),no_double_violations=viol,legal=False,scope='generic covariance arithmetic, not universal no-double legal deck'),chronology='post-seal arithmetic audit using the disclosed 522 toy and formulas')
(R/'POSTSEAL_FINAL.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print('errors',len(errs),'max',mx,'violations',viol,'toy',float(miss),float(wrong))
