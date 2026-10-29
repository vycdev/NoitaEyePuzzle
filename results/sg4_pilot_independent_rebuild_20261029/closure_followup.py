import json,time
from pathlib import Path
from closure_oracle import enumerate_cycles
p=Path(__file__).resolve().parent;rows=[json.loads(x) for x in (p/'generated/independent_rows.jsonl').open()][:16];prior=json.loads((p/'PREPARATION.json').read_text())['closure_crosscheck'];out=[]
for i,(r,v) in enumerate(zip(rows,prior)):
 if v['status']=='UNKNOWN':
  z=enumerate_cycles(r['detected'],15)
  if z['status']=='EXACT':assert z['count']>=r['closures'] if r['closure_status']=='AT_LEAST' else z['count']==r['closures']
  out.append(dict(index=i,arm=r['id'],language=r['language'],budget_seconds=15,previous=v,result=z))
(p/'CLOSURE_FOLLOWUP.json').write_text(json.dumps({'checks':out},indent=2)+'\n');print(json.dumps({'checks':len(out),'exact':sum(x['result']['status']=='EXACT' for x in out)}))
