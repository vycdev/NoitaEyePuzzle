import json,time,random,subprocess,os,pathlib,datetime
from analysis693 import ARMS,tables,render
from bootstrap693 import sample_matrices,intervals
from check_full693 import independent_tables,independent_resamples,independent_intervals,independent_render
import numpy as np
D=pathlib.Path('results/repeat_map_gate_relaxations_20261030');root=pathlib.Path.cwd();G=D/'generated';archive=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main')
jobs=json.load(open(archive/'jobs.json'));rng=random.Random(693);groups={};fixture=[]
for j in jobs:
 t=j['trial'];a=j['id'];g=groups.setdefault(t,{'lang':'en' if t%2 else 'fi','book':t%9})
 fixture.append({'trial':t,'id':a,'language':g['lang'],'book':g['book'],'source_hash':str(t),'eligible':True,'reasons':[],'q':rng.randrange(3)==0,'fail':rng.randrange(256)})
t=time.monotonic();z=tables(fixture,jobs);md=render(z);w=time.monotonic()-t
t=time.monotonic();z2=independent_tables(fixture);assert z==z2 and independent_render(z2)==md;c=time.monotonic()-t
t=time.monotonic();m=sample_matrices(fixture);i=intervals(m);b=time.monotonic()-t
t=time.monotonic();m2=independent_resamples(fixture);assert all(np.array_equal(m[k],m2[k]) for k in m) and i==independent_intervals(m2);bb=time.monotonic()-t
# Genuine factory regeneration in initially empty own storage.
r=G/'replay';trial=jobs[0]['trial'];qs=[j for j in jobs if j['trial']==trial];(r/'timed_jobs.json').write_text(json.dumps(qs));dst=r/'timed_packets.jsonl';assert not dst.exists()
env=os.environ.copy();env.update(EDIT_NAMESPACE='661000000',NOITA_DATA_ROOT=str(root/r/'generated/public'),UV_THREADPOOL_SIZE='1')
t=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(root/r/'worker661.cjs'),str(root/r/'timed_jobs.json'),str(root/dst),os.environ.get('NOITA_693_WORKER_DEADLINE','1793380000')],check=True,env=env);regen=time.monotonic()-t
with open(archive/'packets.jsonl') as f:old=[json.loads(next(f)) for _ in range(5)]
new=[json.loads(x) for x in dst.open()];assert old==new
pilot=json.load(open(D/'PILOT.json'));auth=json.load(open(D/'INPUTS.json'))['allocation']['seconds_including_hashes'];elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(os.environ.get('NOITA_693_START','2026-10-30T11:59:58+00:00'))).total_seconds();remaining=10800-elapsed
components={'archive_stream_authentication_seconds':auth,'dual_full_extrapolated_seconds':pilot['dual_graph_lag_seconds']*45056/90,'production_full_tables_seconds':w,'independent_full_tables_seconds':c,'production_bootstrap_seconds':b,'independent_bootstrap_seconds':bb,'validation_80_packets_seconds':pilot['discovery_floor_physical_five_packets_seconds']*16,'eight_regenerations_seconds':regen*8,'setup_and_comparison_allowance_seconds':120}
forecast=2*sum(components.values())+1200
res={'status':'PASS' if forecast<=remaining else 'INCOMPLETE_RUNTIME','fixture':'full authenticated role allocation with deterministic synthetic failure patterns','fixture_planted_effects':'all eight single failures and identical-role no-effect checked in generated/full_controls.log','setup_and_regeneration_seconds':regen,'regenerated_trial':trial,'regenerated_objects':len(new),'complete_objects_equal':True,'components_seconds':components,'twice_work_plus_delivery_seconds':forecast,'remaining_seconds':remaining,'ninety_minute_aim_fits':elapsed+forecast<=5400,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(D/'RUNTIME.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res))
