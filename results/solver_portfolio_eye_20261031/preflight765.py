print('765_PREFLIGHT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,ast,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from runtime749 import *
clock('delivery_preflight_before');files=[]
for p in sorted(D.glob('*.py')):compile(p.read_text(),str(p),'exec');files.append(p.name)
src=D.parent/'low_density_discovery_20261031/generated/solver/packet749300000.input.json';dst=D/'generated/solver/packet749300000.input.json';assert digest(src)==digest(dst)
pins=read('COPY_PINS.json')
if not any(r['copy']==str(dst.relative_to(D)) for r in pins):pins.append(dict(source=str(src.relative_to(D.parents[1])),copy=str(dst.relative_to(D)),sha256=digest(src),bytes=src.stat().st_size));save('COPY_PINS.json',pins)
repairs=read('REPAIRS.json')
if not any(r['id']==4 for r in repairs):repairs.append(dict(id=4,phase='Stage2 design',kind='bookkeeping',counted=False,event='Corrected the unexecuted N13 build control to the exact historical packet749300000 and Glucose4.1, matching753. New765330013 remains a size-calibration packet only. No measurement changed.',value_changes=False));save('REPAIRS.json',repairs)
save('PREFLIGHT.json',dict(status='PASS',compiled=files,N13_input_sha256=digest(dst),checkpoint=clock('delivery_preflight_checkpoint')))
pins=read('COPY_PINS.json');base=D.parent/'low_density_discovery_20261031';baseline=read('generated/references/FRESH_ROWS.json');assert len(baseline)==6
for name in ['FRESH_ROWS.json','FRESH_OUTPUT_SEAL.json']:
 src=base/name;dst=D/'generated/references'/name;assert digest(src)==digest(dst)
 if not any(r['copy']==str(dst.relative_to(D)) for r in pins):pins.append(dict(source=str(src.relative_to(D.parents[1])),copy=str(dst.relative_to(D)),sha256=digest(src),bytes=src.stat().st_size))
save('COPY_PINS.json',pins)
for r in baseline:assert r['input_sha256']==digest(D/f'generated/solver/packet{r["tag"]}.input.json')
save('GLUCOSE_REFERENCE.json',dict(pinned=True,rerun_on_fresh=False,rows=[{k:r.get(k) for k in ['tag','status','cap','classes','cpu','wall','conflicts','first_class_cpu','input_sha256','output','output_sha256']} for r in baseline]))
