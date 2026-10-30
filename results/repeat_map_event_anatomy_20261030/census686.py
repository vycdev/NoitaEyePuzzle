"""Own all-row reductions; saved membership compared only after row seal."""
import os,json,pathlib,time,collections,datetime
from reducers686 import compact
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030')
start=time.monotonic();dest=G/'census_rows.jsonl';seen=set();n=0;plan=json.loads((D/'AUDIT_PLAN.json').read_text());audit_trials=set(plan['trials']['en']+plan['trials']['fi'])
with dest.open('x') as out,(G/'audit_packets.jsonl').open('x') as audit,(B/'generated/main/packets.jsonl').open() as source:
 for line in source:
  p=json.loads(line);r=compact(p);key=(r['trial'],r['arm']);assert key not in seen;seen.add(key)
  if r['E'] or r['trial'] in audit_trials:audit.write(json.dumps(p,separators=(',',':'))+'\n')
  if not r['E']:r.pop('maximal_runs');r.pop('shared_openings')
  r.pop('hits');r.pop('opportunities')
  out.write(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n');n+=1
  if n%512==0:
   print(json.dumps({'rows':n,'seconds':time.monotonic()-start,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}),flush=True)
   assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat('2026-10-30T12:49:12+00:00'),'delivery reserve'
assert n==45056
rows={}
with dest.open() as f:
 for line in f:
  r=json.loads(line);rows[r['trial'],r['arm']]=(r['C'],r['E'])
saved={}
with (B/'generated/main/rows.jsonl').open() as f:
 for line in f:
  r=json.loads(line);key=r['trial'],r['id'];assert key not in saved;saved[key]=(r['group_corner'],r['E'])
assert rows.keys()==saved.keys()
diffs=[{'trial':k[0],'arm':k[1],'own':v,'saved':saved[k]} for k,v in rows.items() if v!=saved[k]]
counts=collections.Counter(a for (t,a),(c,e) in rows.items() if e)
result={'status':'PASS' if not diffs else 'DISCREPANCY','rows':len(rows),'own_E_counts':dict(counts),'membership_discrepancies':diffs,'seconds':time.monotonic()-start,'row_file_sealed_before_saved_comparison':True}
(D/'CENSUS.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result),flush=True)
