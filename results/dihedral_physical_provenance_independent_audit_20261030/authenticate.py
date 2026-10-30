#!/usr/bin/env python3
"""Hash-only authentication of explicitly named step 511 inputs; no packet parsing."""
import hashlib, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCAL = HERE.parent.parent
PRODUCER = Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
REL = Path('results/prime_degree_group_registers_20261030')
NAMES = ('DESIGN511.json','CELLS.json','PILOT_FREEZE511.json','PILOT_SEAL511.json',
         'MAIN_FREEZE511.json','MAIN_SEAL511.json','GENERATED_MANIFEST.json')
STREAMS = tuple(f'generated/{stage}/{name}' for stage in ('pilot','main') for name in ('jobs.json','packets.jsonl'))
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1048576), b''): h.update(chunk)
    return h.hexdigest()
def entries(name):
    data=json.loads((PRODUCER/REL/name).read_text())
    return {x['path']:x for x in data['files']}
manifest=entries('GENERATED_MANIFEST.json')
freeze=[entries('PILOT_FREEZE511.json'),entries('MAIN_FREEZE511.json')]
seals=[entries('PILOT_SEAL511.json'),entries('MAIN_SEAL511.json')]
checks=[]
for name in NAMES:
    p=PRODUCER/REL/name; q=LOCAL/REL/name
    checks.append(dict(file=name, producer_sha256=digest(p), tracked_copy_equal=q.exists() and digest(q)==digest(p)))
for name in ('DESIGN511.json','CELLS.json'):
    path=str(REL/name); actual=digest(PRODUCER/path)
    for i,es in enumerate(freeze):
        if path in es: checks.append(dict(file=name, authority=('pilot_freeze','main_freeze')[i], match=es[path]['sha256']==actual))
for name in STREAMS:
    path=str(REL/name); p=PRODUCER/path
    row=dict(file=name, exists=p.exists())
    if p.exists():
        actual=digest(p); row.update(sha256=actual, bytes=p.stat().st_size, manifest_match=path in manifest and manifest[path]['sha256']==actual and manifest[path]['bytes']==p.stat().st_size)
        relevant=seals[0 if '/pilot/' in name else 1]
        row['seal_match']=path in relevant and relevant[path]['sha256']==actual and relevant[path]['bytes']==p.stat().st_size
    checks.append(row)
assert all(x.get('tracked_copy_equal',True) and x.get('match',True) and x.get('exists',True) and x.get('manifest_match',True) and x.get('seal_match',True) for x in checks)
result={'scope':'hash-only; packet contents, jobs, scores and producer details not parsed', 'checks':checks}
(HERE/'AUTHENTICATION.json').write_text(json.dumps(result,indent=2)+'\n')
print('PASS',len(checks),'hash checks')
