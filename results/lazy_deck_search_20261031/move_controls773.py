print('773_MOVE_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from native773 import *
from plant773 import truth
from independent773 import lazy
from consumers773 import instrument
clock('move_controls_before')
rows=[]
for tag in [463000000,753100000,749200000,749200100]:
 pk=packet(tag);p=pk['params'];k=truth(tag)['key']
 for kind in [-1,0,1,2]:
  for i in range(128):
   try:kk=mutate(k,p,773090000+tag%1000*10000+(kind+1)*128+i,1+i%8,kind)
   except ValueError:rows.append(dict(tag=tag,kind=kind,status='IMMOBILE'));break
   assert legal(kk,p);rows.append(dict(tag=tag,kind=kind,status='LEGAL'))
for tag in [749200000,749200100]:
 pk=packet(tag);k=truth(tag)['key'];a=Eval(pk).run(k);b=lazy(pk,k);assert (a['DL'],a['nodes'],a['capped'])==(b['DL'],b['nodes'],b['capped'])
def row(n,good=True,ev=10):return dict(n=n,status='FOUND' if good else 'CAP',physical=good,tree=good,source_positive=good,evaluations=ev)
base=[row(7) for _ in range(4)]+[row(6) for _ in range(8)];slower=[row(7,ev=100) for _ in range(4)]+[row(6,ev=100) for _ in range(8)]
assert instrument(base,slower);assert not instrument(base,base);bad=base.copy();bad[0]=row(7,False);bad[1]=row(7,False);assert not instrument(bad,slower)
save('MOVE_CONTROLS.json',dict(rows=rows,gate_positive=True,gate_equal_rejected=True,gate_threshold_rejected=True,late_gate_direct_fixture=True,note='Direct instrument reducer fixtures supplement the pre-cohort serialized branch rehearsal; no cohort value or gate definition changed.'))
# Explicit freeze extension only bounds a formerly unbounded legal-neighbor sampler.
save('MUTATION_FREEZE_EXTENSION.json',dict(sha256=sha(ROOT/'lazy773.cpp'),python_sha256=sha(ROOT/'native773.py'),pair_identical_unordered_excluded=True,finite_reader_neighbor_sampling=True,no_scientific_measurement_changed=True,random_schedule=3))
clock('move_controls_checkpoint')
