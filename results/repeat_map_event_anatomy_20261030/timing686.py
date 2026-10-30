import os,json,pathlib,time,subprocess,shutil,datetime
from audit686 import discover,physical
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030')
pilot=json.loads((D/'PILOT.json').read_text());trials=pilot['trials'];packets=[]
with (B/'generated/main/packets.jsonl').open() as f:
 for line in f:
  p=json.loads(line)
  if p['trial'] in trials[:8]:packets.append(p)
  elif len(packets)==40:break
assert len(packets)==40
t=time.monotonic()
for p in packets[:5]:assert discover(p['S'])==p['H']
discovery=time.monotonic()-t
t=time.monotonic()
for p in packets[:5]:physical(p)
phys=time.monotonic()-t
# Isolated factory copy, input and output all in owned storage.
t=time.monotonic();root=G/'factory_replay';root.mkdir(exist_ok=False);shutil.copy(B/'worker661.cjs',root/'worker661.cjs');shutil.copytree(B/'reused611',root/'reused611');shutil.copytree(B/'generated/public',root/'public')
jobs=[q for q in json.loads((B/'generated/main/jobs.json').read_text()) if q['trial'] in trials[:8]];(root/'jobs.json').write_text(json.dumps(jobs))
env=os.environ.copy();env.update(EDIT_NAMESPACE='661000000',NOITA_DATA_ROOT=str(root/'public'),TMPDIR=str(G),XDG_CACHE_HOME=str(G),UV_THREADPOOL_SIZE='1')
deadline=datetime.datetime.fromisoformat('2026-10-30T14:19:12+00:00').timestamp()
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(root/'worker661.cjs'),str(root/'jobs.json'),str(root/'packets.jsonl'),str(deadline)],check=True,env=env)
new=[json.loads(x) for x in (root/'packets.jsonl').read_text().splitlines()];assert new==packets
regen=time.monotonic()-t
elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-30T11:39:12+00:00')).total_seconds();remaining=5400-elapsed
project=pilot['reducers_seconds']/90*45056+165+pilot['full_size_2000_resample_consumer_seconds']*2+discovery/5*80+phys/5*123+regen
ok=2*project+1200<=remaining and 2*project+1200<=10800-elapsed
r={'status':'PASS' if ok else 'STOP_TIME_GATE','pilot_discovery_5_seconds':discovery,'pilot_physical_5_seconds':phys,'regeneration_seconds':regen,'regenerated_blocks':trials[:8],'regenerated_packets':40,'complete_object_equality':True,'projected_remaining_seconds':project,'double_projection_plus_delivery_seconds':2*project+1200,'remaining_90min_target_seconds':remaining,'elapsed_seconds':elapsed}
(D/'TIMING.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(json.dumps(r))
