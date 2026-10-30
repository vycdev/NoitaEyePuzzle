import json,pathlib,time,subprocess,os
import census648 as C
from bootstrap648 import bootstrap
start=time.monotonic();G=C.G
packets=list(map(json.loads,(G/'pilot_packets.jsonl').read_text().splitlines()))
regen_path=(G/'pilot_rebuilt_timed4.jsonl').resolve();assert not regen_path.exists()
env=dict(os.environ, NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030/generated/public',EDIT_NAMESPACE='632000000')
t=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(C.ROOT/'generator648.cjs'),str((G/'pilot_jobs.json').resolve()),str(regen_path),'1793366076'],check=True,env=env);regeneration=time.monotonic()-t
regen=list(map(json.loads,regen_path.read_text().splitlines())); reb={(p['trial'],p['id']):p for p in regen}
assert all(reb[p['trial'],p['id']]==p for p in packets)
by={(p['trial'],p['id']):p for p in packets}
for t in sorted({p['trial'] for p in packets}):
 for arm in ('R_6_3','K0'):
  p=by[t,arm]
  for pt,ct in zip(p['pt'],p['S']):assert C.codec(p['key'],pt)==ct and C.codec(p['key'],ct,True)==pt
 C.null_checks(by[t,'R_6_3'],by[t,'R_6_3_NULL'])
dst=G/'pilot_discovery.jsonl'
if dst.exists():dst.unlink()
t=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(C.ROOT/'discover648.cjs'),str(G/'pilot_packets.jsonl'),str(dst)],check=True);discovery=time.monotonic()-t
found={(z['trial'],z['id']):z['H'] for z in map(json.loads,dst.read_text().splitlines())};assert all(found[p['trial'],p['id']]==p['H'] for p in packets)
t=time.monotonic();rows=[C.measure(p) for p in packets];measure=time.monotonic()-t
(G/'pilot_rows.json').write_text(json.dumps(rows,sort_keys=True)+'\n')
# Write numeric summary before comparison to target scores.
t=time.monotonic();C.writer(rows,G/'pilot_output');write=time.monotonic()-t
plant=json.loads((G/'plant0.json').read_text());t=time.monotonic();bootstrap(plant);bootstrap_time=time.monotonic()-t
t=time.monotonic();C.writer(json.loads((G/'pilot_rows.json').read_text()),G/'pilot_reconstruction');rebuild=time.monotonic()-t
assert (G/'pilot_output/tables.json').read_bytes()==(G/'pilot_reconstruction/tables.json').read_bytes() and (G/'pilot_output/report.md').read_bytes()==(G/'pilot_reconstruction/report.md').read_bytes()
# Only now compare measured fields with saved 632 results.
scorepath=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030/generated/confirmation/scores.jsonl')
want={(r['trial'],r['id']) for r in rows};scores={}
with scorepath.open() as f:
 for line in f:
  s=json.loads(line);k=s['trial'],s['id']
  if k in want:scores[k]=s
for r in rows:
 s=scores[r['trial'],r['id']]
 for k in ('S2','passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','max_offsets'):assert r[k]==s[k],(r['trial'],r['id'],k,r[k],s[k])
 assert r['lag_hits']==s['lag_counts'] and r['lag_opportunities']==s['opportunities'] and r['J5']==s['joint'] and r['C5']==s['group_corner']
# Time source/key/null regeneration in fresh task-owned storage.
pilot=time.monotonic()-start
forecast=2*(pilot*128+bootstrap_time+rebuild)+1200
receipt={'trials':sorted({p['trial'] for p in packets}),'carriers':12,'all_packets_regenerated_exactly':True,'physical_characters':8*1027,'nulls':4,'discovery_seconds':discovery,'measure_seconds':measure,'bootstrap_full_shape_seconds':bootstrap_time,'reconstruction_seconds':rebuild,'report_seconds':write,'regeneration_seconds':regeneration,'pilot_seconds':pilot,'double_full_forecast_plus_delivery_seconds':forecast,'forecast_pass':forecast<5400 and time.time()+forecast<1793366076}
(C.ROOT/'PILOT.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(json.dumps(receipt,indent=2));assert receipt['forecast_pass']
