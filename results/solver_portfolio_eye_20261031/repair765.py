print('765_REPAIR_AUDIT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,json
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from runtime749 import read,save,digest,clock
rows=[]
for name in ['DETECTION_UNGRADED.json','LADDER_UNGRADED.json']:
 if not (D/name).exists():continue
 for r in read(name):
  if not r.get('output'):continue
  for v in read(r['output'])['classes']:assert v['found_seconds']<r['cap']-.8;rows.append(dict(stem=r['stem'],accepted=v['found_seconds'],cap=r['cap']))
save('CAP_ACCEPTANCE_AUDIT.json',dict(status='PASS',rows=rows,core_sha256=digest(D/'core765.py'),checkpoint=clock('cap_guard_no_value_fix')))
