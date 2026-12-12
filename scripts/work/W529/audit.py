"""Run compiled independent enumeration, then compare the two summaries."""
import json
import subprocess
import time
from bounds import ALLOWED
from replay import inputs
from test import OUT

start = time.perf_counter()
rows,_ = inputs()
stream = ''.join(' '.join(map(str,[len(row)]+row))+'\n' for row in rows)
lines = subprocess.check_output(['generated/work_W529/audit'],input=stream,text=True).splitlines()
assert len(lines)==9
texts = json.loads((OUT/'test.json').read_text())['texts']
audit = []
orig = []
for i,line in enumerate(lines):
    vals = list(map(int,line.split()))
    audit.append({k:vals[2*j:2*j+2] for j,k in enumerate(['forward','inverse','20','-20','22','-22'])})
    errors = [sum(c not in ALLOWED[54] for c in texts[a][i]) for a in ['AB+','AB-','BA+','BA-']]
    assert errors==vals[12:]
    orig.append(errors)
data = dict(scores=audit,literal=orig,seconds=time.perf_counter()-start)
(OUT/'audit.json').write_text(json.dumps(data,indent=1)+'\n')
print(data)
if (OUT/'routes.json').exists():
    assert audit==json.loads((OUT/'routes.json').read_text())['scores']
