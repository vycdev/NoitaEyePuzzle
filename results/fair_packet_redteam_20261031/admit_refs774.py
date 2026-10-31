print('774_ADMIT_REFS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
from consumers774 import ledger_load,seal_state
clock('late_reference_admission_before')
sys.path.insert(0,str(D/'generated/backend'));import runtime749;runtime749.ROOT=D
import core765;core765.D=D
candidates=[]
for tag in range(753500000,753500006):
 out=read(f'generated/solver/pilot_sampler_{tag}.output.json');assert out['classes'];candidates.append((tag,out['classes'][0]))
prior=read('generated/admission_classes.json');known={hit['class_id'] for tag,hit in candidates if tag==753500000}
for hit in prior:
 if hit['class_id'] not in known:candidates.append((753500000,hit));known.add(hit['class_id'])
 if len(candidates)==8:break
assert len(candidates)==8;rows=[]
for tag in range(753500000,753500006):
 pk=packet(tag);p=pk['params'];c,sat,E,norm,labels,h=core765.prepare(pk,'cadical195','M1');C=sat.CNF(E.model);C.sync();names={v.name:i for i,v in enumerate(E.model.proto.variables)}
 for hit_tag,hit in candidates:
  if hit_tag!=tag:continue
  key=hit['key'];deck=key['deck'];inv=[deck.index(label) for label in labels];raw=hit.get('raw_plaintext',hit['plaintext']);order=list(dict.fromkeys(raw));order+=sorted(set(range(p['a']))-set(order),key=lambda j:h[deck[key['read'][j]]]);rename={j:i for i,j in enumerate(order)}
  R=[h[deck[key['read'][j]]] for j in order];U=[[h[deck[key['actions'][j][x]]] for x in inv] for j in order];S=[h[deck[key['S'][x]]] for x in inv];text=split([rename[j] for j in raw],p['lengths'])
  assign=[(f'R{j}',v) for j,v in enumerate(R)]+[(f'U{j}_{x}',U[j][x]) for j in range(p['a']) for x in range(p['n'])]+[(f'S{x}',S[x]) for x in range(p['n'])]+[(f'p{b}_{t}',v) for b,row in enumerate(text) for t,v in enumerate(row)];pins=[C.lit(names[name],value) for name,value in assign];t=time.process_time();status=C.solver.solve(assumptions=pins);row=dict(tag=tag,class_id=hit['class_id'],SAT=status,cpu=time.process_time()-t,assumptions=len(pins))
  if not status:
   core=C.solver.get_core();row['constraint_core']=[dict(name=name,value=value) for (name,value),lit in zip(assign,pins) if lit in core]
  rows.append(row)
 C.solver.delete()
passed=all(r['SAT'] for r in rows);save('CNF_REFS_ADMISSION_LATE_DESCRIPTIVE.json',dict(rows=rows,classes=len(rows),packets=6,label='CNF_ADMITS' if passed else 'CNF_NARROWER',timing='LATE_DESCRIPTIVE, separate from the pre-cohort8-class single-packet admission',checkpoint=clock('late_reference_admission_checkpoint')))
if not passed:
 state=ledger_load(D/'CONTROL_LEDGER.json');state['cnf']='CNF_NARROWER';seal_state(state)
