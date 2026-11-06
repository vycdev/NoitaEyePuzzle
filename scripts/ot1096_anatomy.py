"""Exposed-source depth anatomy; diagnostic cribs carry no no-crib credit."""
from ot1096_tree import *

def freeze():
 clock('stage2_anatomy_freeze_before')
 write(R/'ANATOMY_FREEZE1096.json',dict(before_anatomy_calls=True,report_only=True,tree_unchanged=True,why='DFS pilot samples many adjacent deep leaves. Probe all27children at every nonleaf depth around each exposed true prefix to measure where exact prefix refutation becomes effective. This truth-conditioned sample is not a full-tree survival estimate.',parents=2,nulls=2,depths=list(range(1,9)),children=list(range(27)),node_cap_seconds=3,true_leaf_cap_seconds=300,per_case_worker_budget_seconds=1000,true_prefixes='Exposed1089development plants only; no fresh plant or Eye answer used.',status='FROZEN',files=[pin(ROOT/'scripts/ot1096_anatomy.py')]))
 clock('stage2_anatomy_freeze_complete')

def run(i):
 clock('stage2_anatomy_before',case=i);f=read(R/'ANATOMY_FREEZE1096.json')
 src=read(ROOT/'results/cribdeck_1089_20261106/REFUTATION_FREEZE1089.json');c=next(c for c in src['cases']if c['recipe']=='PORT10'and c['i']==i)
 answer=read(ROOT/c['plant']['path']);values=answer['plaintext'][4][:9];tick=time.monotonic();rows=[]
 for kind in ['plant','null']:
  x=read(G/f'inputs/pilot{i}_{kind}.json');ct=x['ciphertext'];m=x['recipe']
  # Check the complete exposed true hypothesis first; never called a no-crib recovery.
  o,call=solve(m,ct,f'anatomy{i}_{kind}_trueleaf',crib=prefix_crib(values),cap=300)
  correct=None
  if kind=='plant'and o['witnesses']:
   correct=max(sum(a==b for r,s in zip(answer['plaintext'],w['text'])for a,b in zip(r,s))for w in o['witnesses'])
  rows.append(dict(kind=kind,depth=9,true_child=True,diagnostic_true_crib=True,correct=correct,call=call))
  for d in f['depths']:
   for a in f['children']:
    if time.monotonic()-tick+3>f['per_case_worker_budget_seconds']:break
    v=values[:d-1]+[a];o,call=solve(m,ct,f'anatomy{i}_{kind}_d{d}_a{a}',crib=prefix_crib(v),cap=3)
    rows.append(dict(kind=kind,depth=d,child=a,true_child=a==values[d-1],diagnostic_true_crib=False,call=call))
   if time.monotonic()-tick+3>f['per_case_worker_budget_seconds']:break
  write(G/f'anatomy{i}.json',dict(case=i,rows=rows))
 stats=[]
 for kind in ['plant','null']:
  for d in range(1,10):
   rr=[r for r in rows if r['kind']==kind and r['depth']==d]
   stats.append(dict(kind=kind,depth=d,calls=len(rr),empty=sum(r['call']['status']=='COMPLETE'and not r['call']['classes']for r in rr),sat=sum(r['call']['classes']>0 for r in rr),unresolved=sum(r['call']['status'].startswith('UNRESOLVED')for r in rr),seconds=sum(r['call']['seconds']for r in rr),true_child_status=[r['call']['status']for r in rr if r['true_child']],true_leaf_correct=[r['correct']for r in rr if r['diagnostic_true_crib']]))
 write(R/f'ANATOMY{i}_1096.json',dict(report_only=True,case=i,stats=stats,details=pin(G/f'anatomy{i}.json'),frozen_budget_seconds=f['per_case_worker_budget_seconds'],seconds=time.monotonic()-tick,no_crib_gate_credit=False))
 clock('stage2_anatomy_complete',case=i)

if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 else:run(int(sys.argv[2]))
