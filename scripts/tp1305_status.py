"""Read only task-owned checkpoints; no solver calls or process inventory."""
import json
from pathlib import Path
r=Path(__file__).resolve().parents[1]/'results/tcpartial_1305_20261111'
rows=[json.loads(p.read_text()) for p in r.glob('GRADE_*.json')]
parts=[]
for arm in ('oracle','blind','random_oracle','random_blind','corrupt','A','expanded_oracle','expanded_blind'):
 rr=[x for x in rows if x['arm']==arm]
 if rr:parts.append(arm+': '+str(sum(x['certificate'] for x in rr))+' passes / '+str(len(rr))+' completed')
cs=[json.loads(s) for s in (r/'CHILDREN.jsonl').read_text().splitlines()];reaped={c['pid'] for c in cs if c['event']=='reap'};active=[c['tag'] for c in cs if c['event']=='launch' and c['pid'] not in reaped]
print('; '.join(parts)+'. Running: '+', '.join(active))

g=r.parents[1]/'generated/tp1305/outputs'
paths=[]
for p in sorted(g.glob('*_paths_*.json')):
 x=json.loads(p.read_text());paths.append(x['tag']+' '+x['mode']+': '+x['status']+', '+str(len(x['extra_pins']))+' extra')
if paths and any('_paths_' in tag for tag in active):print('Paths: '+'; '.join(paths))
