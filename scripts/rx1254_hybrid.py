"""Retractable soft-row guidance around the unchanged folded1245 puzzle SAT."""
from rx1254_puzzle import *
from rx1254_soft import relax,row_choices
from tc1245_sat import MatrixWords,Cap
from threading import Timer
import numpy as np

def exact(p,output,probs=None,soft_meta=None,soft_budget=0):
 w=MatrixWords(p,output);status='CAPPED';reason='TIME_LIMIT';active=[];exclusions=[];conflicts=[];first=None;restarts=0;stats=dict(setup=0.,SAT_solve=0.,candidate=0.,gate_refine=0.,scalar_conflicts=0.,product=0.,relaxation=soft_budget);timer=Timer(max(.01,w.search_cap-w.elapsed()),w.s.interrupt);timer.daemon=True;timer.start()
 def timed(name,fn,*args,**kw):
  t=time.monotonic()
  try:return fn(*args,**kw)
  finally:stats[name]=stats.get(name,0)+time.monotonic()-t
 def choose(probs):
  if probs is None:return []
  unknown=set(range(w.a))-set(w.literal_T);rows=row_choices(probs,unknown);out=[]
  for r in rows:
   if r['confidence']<.55:continue
   lit=w.action[r['letter']][r['row']][r['value']]
   if abs(lit)==w.true:continue
   out.append(dict(r,lit=lit))
   if len(out)>=384:break
  return out
 try:
  if not timed('setup',w.setup):status='UNSAT';reason='EXACT_INITIAL_CONTRADICTION';w.complete=True
  else:
   active=choose(probs);w.progress('setup_done')
   while True:
    w.checktime();assumptions=[r['lit'] for r in active];ok=timed('SAT_solve',w.s.solve_limited,assumptions=assumptions,expect_interrupt=True);w.rounds+=1
    if ok is None:raise Cap('SAT_TIME_LIMIT')
    if not ok:
     if active:
      core=set(w.s.get_core() or assumptions);hits=[r for r in active if r['lit'] in core]
      if not hits:
       status='UNSAT';reason='EXACT_BASE_UNSAT';w.complete=True;break
      worst=min(hits,key=lambda r:(r['confidence'],r['margin']));depth=len(active)
      if first is None:first=depth
      # UNSAT under a core forbids its conjunction, not any individual row.
      # Row exclusions are soft only; they are never permanent SAT clauses.
      active.remove(worst);exclusions.append((worst['letter'],worst['row'],worst['value']));conflicts.append(dict(depth=depth,core_size=len(core),released={k:v for k,v in worst.items() if k!='lit'}))
      if len(conflicts)%32==0 and restarts<2 and w.search_cap-w.elapsed()>30:
       allowed=min(15.,.1*(w.search_cap-w.elapsed()));t=time.monotonic();probs,more=relax(p,allowed,seed=125400+restarts,max_iterations=18,exclusions=exclusions);stats['relaxation']+=time.monotonic()-t;restarts+=1
       # Preserve surviving assumptions, refresh only their confidence order.
       for r in active:r['confidence']=float(probs[r['letter'],r['row'],r['value']])
      continue
     status='SAT' if w.keys else 'UNSAT';reason='EXHAUSTED_EXACT_CNF';w.complete=True;break
    sm={v for v in w.s.get_model() if v>0};T,q,pt=timed('candidate',w.candidate,sm);refined=timed('gate_refine',w.gate_refine,sm,T)
    if refined:continue
    bad=timed('scalar_conflicts',w.scalar_conflicts,T,q,pt)
    if bad:
     new=[c for c in bad if (c[1],c[0]) not in w.active_obs];assert new,'SEMANTICALLY_EXACT_ACTIVE_PRODUCTS_CONTRADICT'
     for c in new[:p.get('products_per_round',4)]:timed('product',w.product,c[1],c[0])
     continue
    key=dict(T=T,q=q,plaintext=pt);model.verify(p,key);w.checktime();w.keys.append(key);status='SAT';reason='INDEPENDENT_PHYSICAL_AND_PULL_REPLAY';break
 except Cap as e:reason=str(e)
 finally:
  w.search_stopped=w.elapsed();timer.cancel();w.progress('finished');w.s.delete()
 out=dict(utc=utc(),status=status,reason=reason,complete=w.complete,keys=w.keys,seconds=w.elapsed(),search_stopped_seconds=w.search_stopped,progress=w.progress_data,soft=soft_meta,decimation=dict(initial_rows=min(384,len(active)+len(conflicts)),remaining_rows=len(active),first_SAT_conflict_depth=first,conflicts=conflicts,soft_restarts=restarts,exclusions_are_soft_only=True),timing=stats);write(output,out);return out

def solve(p,output,mode='hybrid'):
 if mode=='base':return exact(p,output)
 budget=min(120.,p['cap']*.4);probs,meta=relax(p,budget,seed=p.get('soft_seed',1254),max_iterations=p.get('soft_iterations',240));np.save(str(output)+'.marginals.npy',probs)
 # Proposals are saved before exact search, including on a later timeout.
 write(str(output)+'.soft.json',meta)
 return exact(p,output,probs,meta,meta['seconds'])
if __name__=='__main__':
 p=read(sys.argv[2]);out=solve(p,sys.argv[3],sys.argv[1]);print(out['status'],round(out['seconds'],3),out['decimation']['first_SAT_conflict_depth'],flush=True)
