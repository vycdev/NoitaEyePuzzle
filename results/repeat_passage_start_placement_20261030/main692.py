#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,datetime,time,collections,hashlib,sys
from fractions import Fraction as F
import placement692 as P, independent692 as I
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main');START=datetime.datetime.fromisoformat('2026-10-30T11:51:29+00:00');LIMIT=10800;RESERVE=1200
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();d=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,remaining=LIMIT-elapsed);print(json.dumps(d),flush=True)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(d)+'\n')
 if elapsed>=LIMIT-RESERVE:raise TimeoutError(stage)
 return d
def save(name,x):(D/name).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
pilot=json.load(open(D/'PILOT.json'));assert pilot['status']=='PASS';clock('main_before');start=time.monotonic();jobs=json.load(open(SRC/'jobs.json'));rows=[];counts=collections.Counter(); out=G/'compact_rows.jsonl'
with (SRC/'packets.jsonl').open() as pf,(SRC/'rows.jsonl').open() as rf,out.open('w') as f:
 for idx,(ps,rs) in enumerate(zip(pf,rf)):
  p=json.loads(ps);r=json.loads(rs);j=jobs[idx];assert (p['id'],p['trial'])==(j['id'],j['trial'])
  q=P.reduce_packet(p,r); rows.append(q);counts[q['id']]+=1;f.write(json.dumps(q,sort_keys=True,separators=(',',':'))+'\n')
  if (idx+1)%8192==0:clock('main_reduced_'+str(idx+1))
 assert pf.readline()=='' and rf.readline()=='' and len(rows)==len(jobs)==45056
P.validate_allocation(rows,[(j['id'],j['trial']) for j in jobs]);assert counts=={'K0':16384,'R_6_3':16384,'R_8_0':4096,'R_6_2':4096,'R_4_3':4096}
loaded=P.read_rows(out); assert rows==loaded
clock('main_rows_checkpoint');target_data=json.load(open(D/'TARGET_PROJECTION.json')); target=P.stream(target_data['windows']);assert target==P.literal(target_data['windows'])
t=time.monotonic();first=P.consume(loaded,target,replicates=2000);save('SUMMARY.json',first);(D/'TABLES.md').write_text(P.markdown(first));clock('main_primary_report_checkpoint')
second=I.reconstruct(loaded,target,reps=2000);assert first==second and P.markdown(first)==I.render(second)
clock('main_independent_report_checkpoint');save('MAIN_CHECKPOINT.json',dict(status='PASS',carriers=len(rows),arm_counts=dict(counts),target_endpoint_routes_agree=True,all_carrier_endpoint_routes_agree=True,stored_corner_predicate_agree=True,report_bootstrap_independent_agree=True,markdown_independent_agree=True,whole_source_block_resamples=2000,seconds=time.monotonic()-start,report_seconds=time.monotonic()-t,physical_and_slow_audit='PILOT.json',seed_regeneration='PILOT.json',whole_cohort_floor_reconstruction='not independently reconstructed from ciphertext'))
