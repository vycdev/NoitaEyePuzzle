#!/Users/vycdev/eyeloop/venv/bin/python
import os,sys,pathlib,json,time,datetime,subprocess,collections,shutil
from fractions import Fraction as F
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'; C=G/'closure'; SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main');sys.path.insert(0,str(C/'reused611'))
import audit611 as A
from second599 import verify
import placement692 as P, independent692 as I
START=datetime.datetime.fromisoformat('2026-10-30T11:51:29+00:00'); LIMIT=10800;RESERVE=1200
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();d=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,remaining=LIMIT-elapsed);print(json.dumps(d),flush=True)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(d)+'\n')
 if elapsed>=LIMIT-RESERVE:raise TimeoutError(stage)
 return d
def save(n,x):(D/n).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
clock('pilot_before'); t0=time.monotonic();jobs=json.load(open(SRC/'jobs.json')); ids=list(dict.fromkeys(j['trial'] for j in jobs))[:16]; selected=set(ids); assert len(ids)==16
packets=[];rawrows=[];io0=time.monotonic();n=0
with (SRC/'packets.jsonl').open() as pf,(SRC/'rows.jsonl').open() as rf:
 for ps,rs in zip(pf,rf):
  p=json.loads(ps);r=json.loads(rs);n+=1
  if p['trial'] in selected:packets.append(p);rawrows.append(r)
  if n==512:break
io=time.monotonic()-io0;assert len(packets)==80
assert collections.Counter(p['language'] for p in packets if p['id']=='K0')=={'en':8,'fi':8}
assert len({p['book']['id'] for p in packets})==9
assert all(len([p for p in packets if p['trial']==t])==5 for t in ids)
clock('pilot_io_checkpoint');t=time.monotonic();reduced=[P.reduce_packet(p,r) for p,r in zip(packets,rawrows)];endpoint=time.monotonic()-t
P.validate_allocation(reduced,[(p['id'],p['trial']) for p in packets]);target0=json.load(open(D/'TARGET_PROJECTION.json'));target=P.stream(target0['windows']);assert target==P.literal(target0['windows'])
t=time.monotonic();a=P.consume(reduced,target,replicates=2000);b=I.reconstruct(reduced,target,reps=2000);assert a==b and P.markdown(a)==I.render(b);report=time.monotonic()-t
clock('pilot_endpoint_report_checkpoint'); audits=[];physical=0;phys_time=0;detect_time=0
for index,(p,r) in enumerate(zip(packets,rawrows)):
 t=time.monotonic();physical+=verify(p);phys_time+=time.monotonic()-t
 t=time.monotonic();H=A.slow_detect(p['S']);assert H==p['H']; slow=A.slow_floors(p['S'],H)
 for k,v in slow.items(): assert r[k]==v,(p['id'],p['trial'],k)
 hit,opp=A.slow_lags(p['S']);assert hit==r['lag_counts'] and opp==r['opportunities'] and sum(hit[:32])==r['S2']
 assert P.corner(r)==r['group_corner'];detect_time+=time.monotonic()-t
 audits.append(dict(id=p['id'],trial=p['trial'],language=p['language'],book=p['book']['id'],windows=len(H)))
 if (index+1)%5==0:clock('pilot_slow_'+str(index+1))
clock('pilot_slow_physical_checkpoint'); chosen=[]
for lang in ('en','fi'):
 chosen.extend([t for t in ids if next(p['language'] for p in packets if p['trial']==t)==lang][:4])
qjobs=[j for j in jobs if j['trial'] in chosen];assert len(qjobs)==40
replay=C/'seed_replay_final';replay.mkdir(exist_ok=False);(replay/'jobs.json').write_text(json.dumps(qjobs));dest=replay/'packets.jsonl';env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(C/'public'),EDIT_NAMESPACE='661000000',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',UV_THREADPOOL_SIZE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
t=time.monotonic();deadline=(START+datetime.timedelta(seconds=LIMIT-RESERVE)).timestamp();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(C/'worker661.cjs'),str(replay/'jobs.json'),str(dest),str(deadline)],env=env,check=True,timeout=max(1,deadline-time.time()));regen=time.monotonic()-t
actual=[json.loads(x) for x in dest.open()]; expected=[p for p in packets if p['trial'] in chosen];assert actual==expected
for p in actual:
 r=next(r for r in rawrows if (r['id'],r['trial'])==(p['id'],p['trial']));assert P.reduce_packet(p,r) in reduced
clock('pilot_regeneration_checkpoint')
# Source of forecast: separately timed sequential I/O sample and endpoint calculations,
# plus both full-size 2000-resample consumers from pre-pilot control, with conservative margin.
fixture=json.load(open(D/'CONSUMER_CONTROLS.json')); projected=io/512*45056+endpoint/80*45056+fixture['seconds']
now=clock('pilot_budget_check');required=2*projected+RESERVE; passed=required<=5400 and required<=now['remaining']
save('PILOT.json',dict(status='PASS' if passed else 'TIME_GATE_FAIL',sample_blocks=ids,sample_packets=audits,language_counts={'en':8,'fi':8},books=sorted({p['book']['id'] for p in packets}),physical_packets=len(packets),physical_characters=physical,regenerated_blocks=chosen,regenerated_packets=len(actual),full_packet_equality=True,timing_seconds={'sequential_io_512':io,'endpoint_80':endpoint,'pilot_report_both_consumers':report,'slow_discovery_80':detect_time,'physical_replay_80':phys_time,'seed_regeneration_40':regen,'whole_pilot':time.monotonic()-t0},projected_remaining_seconds=projected,twice_plus_delivery_reserve=required,limits={'pipeline':5400,'hard_remaining':now['remaining']}))
