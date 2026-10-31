print('774_ASSUME_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sampler774 import *
clock('stage2_admission_before')
sys.path.insert(0,str(D/'generated/backend'));import runtime749;runtime749.ROOT=D
import core765;core765.D=D
pk=packet(753500000);p=pk['params'];r=random.Random(774050000);candidates=[];seen=set();draws=0
while len(candidates)<8:
 k=draw(p,r);draws+=1;hit=accepted(p,k,pk['ciphertext'],dl(k,pk['ciphertext']))
 if hit and hit['class_id'] not in seen:seen.add(hit['class_id']);candidates.append(hit)
 assert draws<200000
save('generated/admission_classes.json',candidates)
c,sat,E,norm,labels,h=core765.prepare(pk,'cadical195','M1');C=sat.CNF(E.model);C.sync();names={v.name:i for i,v in enumerate(E.model.proto.variables)};rows=[]
for hit in candidates:
 k=hit['key'];deck=k['deck'];inv=[deck.index(label) for label in labels];order=list(dict.fromkeys(hit['raw_plaintext']));order+=sorted(set(range(p['a']))-set(order),key=lambda j:h[deck[k['read'][j]]]);relabel={j:i for i,j in enumerate(order)}
 R=[h[deck[k['read'][j]]] for j in order];U=[[h[deck[k['actions'][j][x]]] for x in inv] for j in order];S=[h[deck[k['S'][x]]] for x in inv]
 assign=[(f'R{j}',v) for j,v in enumerate(R)]+[(f'U{j}_{x}',U[j][x]) for j in range(p['a']) for x in range(p['n'])]+[(f'S{x}',S[x]) for x in range(p['n'])]
 text=split([relabel[j] for j in hit['raw_plaintext']],p['lengths']);assign += [(f'p{b}_{t}',v) for b,row in enumerate(text) for t,v in enumerate(row)]
 pins=[C.lit(names[name],val) for name,val in assign];t=time.process_time();status=C.solver.solve(assumptions=pins)
 rows.append(dict(class_id=hit['class_id'],SAT=status,cpu=time.process_time()-t,assumptions=len(pins),physical_replays=2));save('CNF_ADMISSION_ROWS.json',rows)
 if not status:
  core=C.solver.get_core();save('CNF_UNSAT_CORE.json',[dict(name=name,value=val) for (name,val),lit in zip(assign,pins) if lit in core])
C.solver.delete();save('CNF_ADMISSION.json',dict(label='CNF_ADMITS' if all(r['SAT'] for r in rows) else 'CNF_NARROWER',classes=len(rows),draws=draws,rows=rows,scope='full canonical text plus normalized effective key witness supplied as assumptions',checkpoint=clock('stage2_admission_checkpoint')))
