"""Frozen1265 fitter and converter, repaired initialization, new support SAT.

Original120s warm tables rank candidate pools. Fitting remains capped at400s
inside the inclusive600s call. Remaining time goes to r=2,4,8,16 in fixed
fractions. Whole-text replay can finish a call at any earlier stage.
"""
from cg1268_common import *
import cg1268_solver as core
import cg1268_support as support
from cg1268_exact import SupportWords
from cg1268_legality import feasible
import numpy as np

def solve(p,output):
 output=Path(output);start=float(os.environ.get('TC1245_CASE_STARTED_MONO',time.monotonic()));os.environ['TC1245_CASE_STARTED_MONO']=str(start)
 warm_holder={};stages=[];original_warm=support.warm_relax;original_selector=support.select_support
 def capture(*args,**kwargs):
  z,meta=original_warm(*args,**kwargs);warm_holder['tables']=z.copy();np.save(str(output)+'.warm.npy',z);return z,meta
 support.warm_relax=capture
 if p.get('degraded_initial_supports'):
  def degraded_selector(scores,allowed,s):
   cols=np.flatnonzero((allowed==0).any(axis=0));assert len(cols)==1
   j=core.model.banks(len(scores),p.get('a',27)).index(int(cols[0]));pool=p['degraded_initial_supports'][str(j)]
   assert feasible(pool,allowed)and len(pool)==s
   return pool,dict(controlled_degradation=True)
  support.select_support=degraded_selector
 def fit(pp,seconds,*args,**kwargs):return support.relax(pp,min(400.,pp['cap']*2/3),*args,**kwargs)
 core.relax=fit
 def exact(pp,op,probs,rounded):
  warm=warm_holder['tables'];n=pp.get('n',83);a=pp.get('a',27);s=pp['support'];unknown=sorted(set(range(a))-{int(j)for j in pp.get('fixed_actions',{})}-{0})
  order={j:sorted(range(n),key=lambda r:(-float(1-warm[j,r,r]),r))for j in unknown}
  remaining=pp['cap']-(time.monotonic()-start)-2.;assert remaining>0
  last=None
  for r,fraction in ((2,.125),(4,.20),(8,.275),(16,.40)):
   elapsed=time.monotonic()-start;target=pp['cap']-1 if r==16 else min(pp['cap']-1,elapsed+remaining*fraction)
   if target-elapsed<2:continue
   sub=dict(pp,cap=target,candidate_supports={str(j):sorted(order[j][:min(n,s+r)])for j in unknown},diagnostic_marginals=str(output)+'.marginals.npy')
   subout=Path(str(output)+f'.r{r}.json');out=SupportWords(sub,subout).run();last=out
   stages.append(dict(r=r,status=out['status'],reason=out['reason'],seconds_at_finish=time.monotonic()-start,output=pin(subout),progress=out.get('progress')))
   if out['keys']:break
  assert last is not None,'NO_TIME_FOR_EXACT_POOL'
  last['seconds']=time.monotonic()-start;last['pool_stages']=stages;return last
 core.exact=exact
 try:out=core.solve(p,output)
 finally:support.warm_relax=original_warm;support.select_support=original_selector
 out['seconds']=time.monotonic()-start;out['pool_stages']=stages
 out['support_exchange_evidence']=dict(EM_accepted=out.get('soft',{}).get('accepted_support_moves',0),backend_membership_exchanges=0,core_swaps=0,backend_used=bool(stages),per_letter=[])
 if out['keys']:
  T=out['keys'][0]['T'];warm=warm_holder.get('tables');initial=p.get('degraded_initial_supports',out.get('soft',{}).get('support_pools',{}));details=[]
  for j in range(1,p.get('a',27)):
   final={r for r,v in enumerate(T[j])if r!=v};init=set(initial.get(str(j),initial.get(j,[])))
   if not init and warm is not None:init=set(sorted(range(len(T[j])),key=lambda r:(-float(1-warm[j,r,r]),r))[:p['support']])
   details.append(dict(letter=j,initial=sorted(init),final=sorted(final),exchanges=len(final-init)))
  out['support_exchange_evidence']['per_letter']=details
  out['support_exchange_evidence']['selected_support_changes']=sum(v['exchanges']for v in details)
  if stages:out['support_exchange_evidence']['backend_membership_exchanges']=sum(v['exchanges']for v in details)
 write(output,out);print('PIPELINE',out['status'],round(out['seconds'],3),flush=True);return out

if __name__=='__main__':solve(read(sys.argv[1]),sys.argv[2])
