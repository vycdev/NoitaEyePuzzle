print('765_STAGE2_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from harness765 import *
from core765 import BACKENDS
clock('stage2_before');start=time.monotonic()
for _ in range(4):calibration()
ledger=read('CONTROL_LEDGER.json');backends=[b for b in BACKENDS if b not in ledger['excluded']];best=read('BEST.json')['best'];freeze=dict(backends=BACKENDS,admitted=backends,best=best,fresh=list(range(753500000,753500006)),saved=[749200000,749200001],cap=240,order='packet then backend; saved last',grader='pinned consumers749.grade_text',source_key_law='unchanged model518 scale1',code_sha256={p.name:digest(p) for p in D.glob('*.py')},checkpoint=clock('stage2_frozen'));save('STAGE2_FREEZE.json',freeze)
# Existing failed-control backends are explicitly not run, never assigned zeros.
jobs=[job(t,b,240,prefix='eye') for t in list(range(753500000,753500006))+[749200000,749200001] for b in backends]
rows=batch(jobs,'EYE',min(start+5700,read('START.json')['monotonic']+10900))
for b in ledger['excluded']:
 for t in list(range(753500000,753500006))+[749200000,749200001]:rows.append(dict(**job(t,b,240,prefix='eye'),status='NOT_RUN',complete=False,classes=None,first_class=None,blocker='FAILED_CONTROL: '+ledger['excluded'][b]))
order={(t,b):i for i,(t,b) in enumerate((t,b) for t in list(range(753500000,753500006))+[749200000,749200001] for b in BACKENDS)};rows.sort(key=lambda r:order[r['tag'],r['backend']]);save('EYE_UNGRADED.json',rows);save('EYE_OUTPUT_SEAL.json',dict(sealed=True,rows=len(rows),outputs=[dict(stem=r['stem'],output=r.get('output'),sha256=r.get('output_sha256')) for r in rows],checkpoint=clock('stage2_checkpoint')))
