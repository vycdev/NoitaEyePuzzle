from common745 import *
from fixtures743 import primitive
import numpy as np
from scipy.stats import binom

def necessary(n,pa,pb,overlap):
 plus=pa-overlap;minus=pb-overlap;p=plus+minus
 if p<=0:return 0.
 cuts=load(P/'COUNT_QUANTILE_BOUNDARIES.json')['paired_exact_cutoffs'][str(n)]
 return float(np.dot(binom.pmf(np.arange(n+1),n,p),binom.sf(np.array(cuts)-1,np.arange(n+1),plus/p)))
def power(cell,n,reps=200):
 plan=load(P/'POWER_PLANNING.json');law=cell.split('__')[0]+'__K0';pc=plan['rates'][law]['corner'];pb=plan['K0']['corner'];pn=plan['null']['corner'];pe=plan['rates'][law]['E'];be=plan['K0']['E'];null_n=min(512,n);caps={};rng=np.random.default_rng(745080000+n)
 for coupling in ('independent','maximally_nested','disjoint'):
  ov=lambda x,y:x*y if coupling=='independent' else min(x,y) if coupling=='maximally_nested' else max(0,x+y-1)
  ck=necessary(n,pc,pb,ov(pc,pb));cn=necessary(null_n,pc,pn,ov(pc,pn));caps[coupling]=dict(K0=ck,own_null=cn,necessary_upper_bound=min(ck,cn))
 save('POWER_NECESSARY_'+cell+'.json',dict(n=n,null_n=null_n,planning=plan,couplings=caps))
 results={};lp=G/'power_ledger.json';ledger=load(P/'CONTROL_LEDGER.json');ledger.update(power_lower=1,no_eligible=False,killed=False);ledger['repairs']=load(P/'REPAIRS.json');save(lp.name,ledger,G)
 for coupling in caps:
  # A necessary cap below.80 proves the gate impossible under this planning law.
  count=2 if caps[coupling]['necessary_upper_bound']<.8 else reps;verdicts=collections.Counter()
  for rep in range(count):
   u=rng.random((n,5));uc=u[:,0];ub=u[:,1] if coupling=='independent' else uc if coupling=='maximally_nested' else (uc-pc)%1;un=u[:,2] if coupling=='independent' else uc if coupling=='maximally_nested' else (uc-pc-pb)%1;cf=uc<pc;bf=ub<pb;nf=un<pn;ce=cf&(u[:,3]<(pe/pc if pc else 0));bevents=bf&(u[:,4]<(be/pb if pb else 0));rows=[]
   for i in range(n):
    for a in BASES:rows.append(derive(primitive(i,a,bool(bf[i]),j=40,q=bool(bevents[i]))))
    rows.append(derive(primitive(i,cell,bool(cf[i]),j=111,q=bool(ce[i]))))
    if i<null_n:
     for a in BASES+(cell,):rows.append(derive(primitive(i,a+'_NULL',bool(nf[i]),j=50)))
   z=finalizer(json.loads(json.dumps(rows)),[cell],lp);verdicts[z['cells'][cell]['all']['verdict']]+=1
  k=sum(verdicts[v] for v in ('PARTIAL','CANDIDATE'));results[coupling]=dict(reps=count,success=k,exact95=C.cp(k,count),verdicts=dict(verdicts),necessary_cap=caps[coupling]['necessary_upper_bound'],gate_impossible_proof=caps[coupling]['necessary_upper_bound']<.8)
  clock('power_'+cell+'_'+coupling)
 binding=['independent','maximally_nested'];lower=min(0 if results[k]['gate_impossible_proof'] else results[k]['exact95'][0] for k in binding);z=dict(status='PASS',n=n,null_n=null_n,planning=plan,results=results,qualification_lower=lower,passes80=lower>=.8,completion='Serialized full rows, actual finalizer; deterministic in-band66 and targetOmega ties, positive J111vs40, E sampled inside corners; CANDIDATE split descriptive. A necessary cap below.80 proves failure; two actual-finalizer rehearsals suffice in that branch.')
 save('POWER_'+cell+'.json',z);return z
