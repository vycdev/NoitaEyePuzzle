"""Small read-only status receipt, with no plaintext output."""
import json,datetime
from pathlib import Path
root=Path(__file__).resolve().parents[1];r=root/'results/tctime43_1315_20261111';g=root/'generated/tt1315'
kids=[json.loads(v) for v in (r/'CHILDREN.jsonl').read_text().splitlines()];active={v['pid']:v for v in kids if v['event']=='launch'}
for v in kids:
 if v['event']=='reap':active.pop(v['pid'],None)
rows=[]
for x in active.values():
 log=g/'outputs'/f'{x["tag"]}_seg{x["segment"]}.log'
 lines=log.read_text().splitlines() if log.exists() else []
 rows.append(dict(tag=x['tag'],segment=x['segment'],seed=x['seed'],last_native_status=next((v for v in reversed(lines) if v.startswith('PROGRESS ')),'prefix initialization / exact rounding')))
completed=[]
for tr in sorted(r.glob('*_TRAJECTORY.json')):
 if tr.stem.startswith('harness'):continue
 v=json.loads(tr.read_text());last=v['rows'][-1];completed.append(dict(tag=v['tag'],seconds=last['t'],correct=last['correct'],names=last['names'],gap=last['objective_gap'],certificate=last['certificate']))
print(json.dumps(dict(completed=completed,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),active=rows,completed_calls=sum(v['event']=='reap' for v in kids),verdict=json.loads((r/'VERDICT.json').read_text())['verdict'] if (r/'VERDICT.json').exists() else 'PENDING')))
