import json,pathlib,time,datetime
from audit703 import check
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';t=time.monotonic();pack=[json.loads(x) for x in (G/'pilot_packets.jsonl').read_text().splitlines()];rows=[json.loads(x) for x in (G/'pilot_rows.jsonl').read_text().splitlines()];n=0
for q,r in zip(pack,rows):
 if q.get('status')!='CAP':check(q,r);n+=1
spent=time.monotonic()-t;z=json.loads((D/'PILOT.json').read_text());remaining=(datetime.datetime.fromisoformat('2026-10-30T15:35:42+00:00')-datetime.datetime.now(datetime.timezone.utc)).total_seconds();z['seconds']['independent_audit']=spent;z['projection']['independent_audit']=spent;z['projection']['total']+=spent;z['projection']['twice_plus_reserve']=2*z['projection']['total']+1200;z['projection']['remaining']=remaining;z['status']='PASS' if z['projection']['twice_plus_reserve']<remaining else 'INCOMPLETE_RUNTIME';z['independent_floor_graph_return_run_mask_packets']=n;(D/'PILOT_AUDIT.json').write_text(json.dumps(z,indent=2)+'\n');print(json.dumps(z),flush=True)
