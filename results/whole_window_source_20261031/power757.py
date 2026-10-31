import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from controls757 import primitive,fixture_ledger
from reduce757 import *
import numpy as np

def necessary(n,pa,pb,overlap):
 plus=pa-overlap;minus=pb-overlap;p=plus+minus
 if p<=0:return 0.
 cut=load(P/'COUNT_BOUNDARIES.json')['cutoffs'][str(n)]
 return float(np.dot(binom.pmf(np.arange(n+1),n,p),binom.sf(np.array(cut)-1,np.arange(n+1),plus/p)))

def compute(n,null_n):
 clock('power_before');rng=np.random.default_rng(757080000+n);out=G/'power';out.mkdir(exist_ok=False);result={};couplings=('independent','nested','disjoint');cell='POWER__K0';base='BASELINE__K0';lp=out/'ledger.json';fixture_ledger(lp,power_lower=1.)
 # Complete measurement rows go through the exact same actual finalizer and renderer.
 templates={a:[primitive(t,a,False,a!=base) for t in range(n if not a.endswith('_NULL') else null_n)] for a in (base,cell,cell+'_NULL')}
 for pc in (.015,.0075):
  result[str(pc)]={}
  for coupling in couplings:
   ov=(lambda x,y:x*y) if coupling=='independent' else (lambda x,y:min(x,y)) if coupling=='nested' else (lambda x,y:max(0,x+y-1))
   caps=dict(baseline=necessary(n,pc,.001,ov(pc,.001)),own_null=necessary(null_n,pc,.001,ov(pc,.001)));cap=min(caps.values());reps=200 if cap>=.8 else 2;labels=collections.Counter()
   for rep in range(reps):
    u=rng.random((n,3));uc=u[:,0];ub=u[:,1] if coupling=='independent' else uc if coupling=='nested' else (uc-pc)%1;un=u[:,2] if coupling=='independent' else uc if coupling=='nested' else (uc-pc-.001)%1;flags={base:ub<.001,cell:uc<pc,cell+'_NULL':un[:null_n]<.001};rows=[]
    for t in range(n):
     for a in (base,cell,cell+'_NULL'):
      if t>=len(templates[a]):continue
      r=templates[a][t].copy();r['passages']=18 if flags[a][t] else 0
      if a==base and flags[a][t]:r['component_sizes']=[3]*81+[4]*30
      r=derive(r);r['gates']=gates(r);rows.append(r)
    z=finalizer(json.loads(canon(rows)),[cell],lp);assert z['validation']['status']=='PASS';label=z['cells'][cell]['all']['verdict'];labels[label]+=1;assert renderer(z).startswith(z['verdict'])
   k=labels['PARTIAL']+labels['CANDIDATE'];result[str(pc)][coupling]=dict(necessary_caps=caps,binding_cap=cap,reps=reps,success=k,exact95=C.cp(k,reps),labels=dict(labels),power_impossible_proof=cap<.8,qualification_lower=0 if cap<.8 else C.cp(k,reps)[0]);clock('power_'+str(pc)+'_'+coupling)
 lower=min(result['0.015'][c]['qualification_lower'] for c in ('independent','nested'));z=dict(status='PASS',main_n=n,matched_null_n=null_n,planning_CM=.015,secondary_CM=.0075,baseline_and_null_CM=.001,results=result,power_lower=lower,powered=lower>=.8,binding_couplings=['independent','nested'],necessary_favourable_discordances=7,conditional_primitives='Other PARTIAL conditions fixed favourable in serialized complete rows; exact tests and first-match labels come from actual finalizer. Necessary-test cap below.80 is a proof of failure under that planning coupling, with two full finalizer rehearsals rather than a spurious power estimate.');save('POWER.json',z);clock('power_checkpoint');return z
