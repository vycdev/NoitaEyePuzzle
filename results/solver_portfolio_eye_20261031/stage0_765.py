print('765_STAGE0_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from harness765 import *
from core765 import BACKENDS
clock('stage0_controls_before')
for _ in range(20):calibration()
deadline=read('START.json')['monotonic']+1500
jobs=[job(tag,b,90,mode='build',prefix='identity') for tag in [749200000]+list(range(753500000,753500006)) for b in BACKENDS]
rows=batch(jobs,'IDENTITY',deadline)
hashes={}
for r in rows:
 assert r.get('initial_cnf_sha256'),r
 hashes.setdefault(r['tag'],set()).add(r['initial_cnf_sha256'])
assert all(len(x)==1 for x in hashes.values());save('CNF_BYTE_IDENTITY.json',dict(status='PASS',rows=len(rows),hashes={k:list(v)[0] for k,v in hashes.items()},backends=BACKENDS,stream_format='pinned753 Tap little endian uint32 length, int32 literals'))
rows=batch([job(t,b,90,dose='all_actions_readers',prefix='detect') for t in [749200000,749200001] for b in BACKENDS],'DETECTION',deadline)
rows=batch([job(t,b,45,mode='catalogue',prefix='empty') for t in [463000008,463000009] for b in BACKENDS],'EMPTY',deadline)
clock('stage0_runs_checkpoint')
