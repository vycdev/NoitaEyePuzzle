import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[k]='1'
import json,time,pathlib,collections,subprocess,datetime
from reducers686 import compact
from consumer686 import write,FEATURES
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030')
def clock(label):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-datetime.datetime.fromisoformat('2026-10-30T11:39:12+00:00')).total_seconds();assert elapsed<9600,(label,elapsed)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':label,'utc':now.isoformat(),'elapsed':elapsed})+'\n')
 return elapsed
clock('pilot_before');start=time.monotonic();packets=[];trials=[]
with (B/'generated/main/packets.jsonl').open() as f:
 for line in f:
  p=json.loads(line)
  if p['trial'] not in trials:
   if len(trials)==18:break
   trials.append(p['trial'])
  packets.append(p)
assert len(packets)==90 and len(set(p['book']['id'] for p in packets))==9
load=time.monotonic()-start;out=[];t=time.monotonic()
for p in packets:
 out.append(compact(p));print('reduced',len(out),p['trial'],p['id'],round(time.monotonic()-t,3),flush=True)
reduce_seconds=time.monotonic()-t
by={(r['trial'],r['id']):r for r in map(json.loads,(B/'generated/main/rows.jsonl').open()) if r['trial'] in trials}
for r in out:
 z=by[r['trial'],r['arm']]
 for k in ('R','J','M','S2','Lmax','passages','extras','closures','noncommuting','triangle_agreements','triangle_failures','closure_status'):
  assert r[k]==z[k],(r['trial'],r['arm'],k,r[k],z[k])
 assert r['hits']==z['lag_counts'] and r['opportunities']==z['opportunities'] and r['C']==z['group_corner'] and r['E']==z['E']
clock('pilot_reducers_checkpoint')
# Serialized 45,056-row design with the true allocation and explicit planted IDs.
jobs=json.loads((B/'generated/main/jobs.json').read_text()); rows=[]
for q in jobs:
 trial=q['trial'];arm=q['id'];is_event=(trial%997==0);r={'trial':trial,'arm':arm,'language':'en' if trial%9<3 else 'fi','book':trial%9,'C':True,'E':is_event}
 r.update({f:20 if is_event else 10 for f in FEATURES});rows.append(r)
t=time.monotonic();z=write(json.loads(json.dumps(rows)),G/'pilot_writer',2000,[(q['trial'],q['id']) for q in jobs]);consumer=time.monotonic()-t
for a in ('K0','R_6_3','R_8_0','R_6_2','R_4_3'):assert z['tables'][a+'/all']['differences']['S2']['median_difference']==10
assert len(z['event_ids'])==sum(r['E'] for r in rows)
clock('pilot_consumer_checkpoint')
result={'status':'PASS_PARTIAL','trials':trials,'books':sorted(set((p['language'],p['book']['id']) for p in packets)),'packets':len(packets),'loading_seconds':load,'reducers_seconds':reduce_seconds,'full_size_2000_resample_consumer_seconds':consumer,'planted_event_ids':len(z['event_ids']),'planted_shift':10,'saved_pilot_rows_agree':True,'remaining_timing':['independent discovery','physical audit','genuine regeneration']}
(D/'PILOT.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result),flush=True)
