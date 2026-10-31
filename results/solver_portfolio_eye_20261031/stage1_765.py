print('765_STAGE1_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,time,statistics
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from harness765 import *
from core765 import BACKENDS
from control765 import LADDER
clock('stage1_before');start=time.monotonic()
for _ in range(4):calibration()
ledger=read('CONTROL_LEDGER.json');assert ledger['status']=='DONE' and ledger['sealed'];backends=[b for b in BACKENDS if b not in ledger['excluded']]
rows=batch([job(t,b,120,prefix='ladder') for t in LADDER for b in backends+['glucose41']],'LADDER',min(start+2400,read('START.json')['monotonic']+12900))
scores={b:statistics.median([r['first_class_cpu'] if r.get('first_class_cpu') is not None else 120 for r in rows if r['backend']==b]) for b in backends};best=min(backends,key=lambda b:(scores[b],b!='cadical195',BACKENDS.index(b)));save('BEST.json',dict(best=best,scores=scores,rule='Lowest median first-class CPU over four frozen packets, non-events scored at120s; ties CaDiCaL',selected_before_EYE=True))
rows=batch([job(t,b,60,dose=d,prefix='dose') for t in [749200000,749200001] for b in backends for d in ['two_actions','one_action']],'DOSES',min(start+2400,read('START.json')['monotonic']+12900))
save('STAGE1.json',dict(checkpoint=clock('stage1_checkpoint'),elapsed=time.monotonic()-start,best=best))
