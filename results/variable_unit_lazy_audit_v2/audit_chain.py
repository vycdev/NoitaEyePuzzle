import itertools, json, importlib.util
from functools import lru_cache
from pathlib import Path
spec=importlib.util.spec_from_file_location('lazy',Path('scratch/variable_unit_lazy_audit_v2/lazy_solver.py')); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def oracle(ix,pos,w,bl,sl,mw):
    rem=bl-ix[-1]-1
    @lru_cache(None)
    def rec(step,prev):
        if step==len(ix)-1:return prev+w+rem<=sl
        gap=ix[step+1]-ix[step]-1
        return any(rec(step+1,p) for p in pos if prev+w+gap<=p<=prev+w+mw*gap)
    return any(rec(0,p) for p in pos if p>=ix[0])
cases=0; forced=0
metrics={'lazy_state_visits':0,'lazy_fallbacks':0,'lazy_forced_fallbacks':0,'lazy_true':0,'lazy_false':0}
for sl in range(1,6):
 for mask in range(1,1<<sl):
  pos=[p for p in range(sl) if mask>>p&1]
  for n in range(1,4):
   for ix in itertools.combinations(range(5),n):
    for w in (1,2):
     for mw in (w,3):
      for bl in (ix[-1]+1,5):
       e=oracle(ix,pos,w,bl,sl,mw); a=m.chain_possible(ix,pos,w,bl,sl,mw); f=m.chain_possible(ix,pos,w,bl,sl,mw,metrics,force_fallback=True); b=m.chain_possible_full(ix,pos,w,bl,sl,mw)
       if (a,f,b)!=(e,e,e):raise SystemExit(f'mismatch {ix,pos,w,bl,sl,mw,e,a,f,b}')
       cases+=1; forced+=1
ix=tuple(range(0,120,2)); pos=list(range(200)); a=m.chain_possible(ix,pos,1,300,200,3,metrics); b=m.chain_possible_full(ix,pos,1,300,200,3)
if a!=b or metrics['lazy_fallbacks']<1 or metrics['lazy_forced_fallbacks']!=forced: raise SystemExit(f'fallback failure {metrics} {a} {b}')
print(json.dumps({'cases_lazy_full_literal_and_forced':cases,'adversarial_auto_fallback_exercised':True,'metrics':metrics},sort_keys=True))
