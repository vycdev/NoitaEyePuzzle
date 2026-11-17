"""Read only this task's receipts and worker logs; no answer access."""
import datetime as dt, json
from pathlib import Path
root=Path(__file__).resolve().parents[2]
r=root/'results/bank25_1363_20261117'
g=root/'generated/b25_1363'
live={}
for line in (r/'WORKERS.jsonl').read_text().splitlines():
    row=json.loads(line)
    if row['event']=='launch':live[row['pid']]=row
    elif row['event']=='reap':live.pop(row['pid'],None)
result=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),sealed_pool_outputs=len((r/'POOL_SEALS.jsonl').read_text().splitlines()) if (r/'POOL_SEALS.jsonl').exists() else 0,sealed_arm_outputs=len(list(r.glob('SEALED_*.json'))),pilot_complete=(r/'STAGE2_PILOT.json').exists(),development_complete=(r/'STAGE2.json').exists(),active=[])
for row in live.values():
    lines=(g/f'outputs/{row["tag"]}.worker.log').read_text().splitlines()
    result['active'].append(dict(tag=row['tag'],latest=lines[-1] if lines else 'ascent or prefix preparation'))
print(json.dumps(result))
