import json,time,pathlib,datetime,statistics
import analysis597 as A
from inverse597 import codec
D=pathlib.Path(__file__).resolve().parent;qs=A.read(D/'generated/pilot/packets.jsonl');times={};rejects=[]
for q in qs:
 t=time.monotonic()
 for x,y in zip(q['pt'],q['S']):
  assert codec(q['key'],x)[0]==y and codec(q['key'],y,True)[0]==x
  assert all(a!=b for a,b in zip(y,y[1:]))
 A.score(q);times.setdefault(q['id'],[]).append(time.monotonic()-t)
 if q['id']=='K0':rejects.append(dict(trial=q['trial'],source=q['source_rejections'],source_attempts=q['source_attempts'],key_attempts=q['key_attempts'],core_attempts=q['core_attempts']))
worst=max(statistics.mean(t) for t in times.values());forecast=2*(64+8)*5*worst+2*(64+8)/16*7.20
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if forecast<5400 and json.loads((D/'SENSITIVITY.json').read_text())['sensitivity']>=.8 else 'BUDGET_STOP','pilot_blocks':16,'packets':len(qs),'largest_cell_mean_seconds':worst,'per_cell_seconds':{k:statistics.mean(v) for k,v in times.items()},'forecast_seconds':forecast,'formula':'2 * (64 main + 8 validation) * 5 cells * largest mean physical decode+score cost + 2 * 72/16 * pilot source generation 7.20 seconds','research_limit_seconds':5400,'delivery_reserve_seconds':1200,'source_and_key_rejections':rejects}
A.save(D/'PILOT_GATE.json',result);print(json.dumps({k:v for k,v in result.items() if k!='source_and_key_rejections'},indent=2))
