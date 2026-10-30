from common704 import *
from counters704 import score,physical_verify,null_verify,returns
from independent704 import independent_returns,verify_row
from controls704 import allocation
from summary704 import run as report
from audit_summary704 import rebuild

def produce(stage,trials,nulls,base):
 base.mkdir(exist_ok=False);jobs=[dict(trial=t,stage=stage,null=t in nulls) for t in trials];save('jobs.json',jobs,base)
 tick=time.monotonic();node('worker704.cjs',base/'jobs.json',base/'packets.jsonl',START.timestamp()+CAP-RESERVE,timeout=clock(stage+'_generation_before'));elapsed=time.monotonic()-tick
 packets=rows(base/'packets.jsonl');allocation(packets,jobs)
 # Source and deck sharing are measured from complete objects.
 by={(p['trial'],p['id']):p for p in packets};shares=[]
 for t in trials:
  originals=[by[t,a] for a in ARMS];assert len({p['source_hash'] for p in originals})==1
  assert all(p['pt']==originals[0]['pt'] for p in originals)
  shares.append(dict(trial=t,same_source=True,all_three_decks_identical=all(p['key']['deck']==originals[0]['key']['deck'] for p in originals)))
 save('SHARING.json',shares,base);return packets,elapsed

def measure(packets,base):
 tick=time.monotonic();by={(p['trial'],p['id']):p for p in packets};scores=[];chars=originals=nulls=caps=0
 for i,p in enumerate(packets):
  if p['status']=='SUCCESS':
   if p['control']:null_verify(p,by[p['trial'],p['parent_id']]);nulls+=1
   else:chars+=physical_verify(p);originals+=1
  else:assert p['status']=='CAP' and p['control'];caps+=1
  r=score(p)
  if p['status']=='SUCCESS':
   for k,v in independent_returns(p['S']).items():assert r[k]==v,(p['trial'],p['id'],k)
  scores.append(r)
  if (i+1)%96==0:clock(base.name+'_counters_'+str(i+1))
 jsonlines(base/'rows.jsonl',scores);elapsed=time.monotonic()-tick
 save('MEASUREMENT.json',dict(status='PASS',originals=originals,original_characters=chars,encode_and_decode=True,null_successes=nulls,null_caps=caps,all_null_constraints=True,independent_lag_first_risk_arrays=originals+nulls,seconds=elapsed),base);return scores,elapsed

def slow_audit(packets,scores,trials,base):
 selected=[p for p in packets if p['trial'] in trials];jsonlines(base/'slow_packets.jsonl',selected);tick=time.monotonic();node('audit704.cjs',base/'slow_packets.jsonl',base/'slow_discovery.json',timeout=clock(base.name+'_literal_before'));by={(r['trial'],r['id']):r for r in scores};count=0
 for p in selected:
  if p['status']=='SUCCESS':verify_row(p,by[p['trial'],p['id']]);count+=1
 elapsed=time.monotonic()-tick;save('SLOW_AUDIT.json',dict(status='PASS',trials=trials,distinct_blocks=len(trials),languages=dict(collections.Counter('en' if t%9<3 else 'fi' for t in trials)),books=sorted({t%9 for t in trials}),carrier_successes=count,carrier_attempts=len(selected),seconds=elapsed,checks='literal canonical discovery; independent BFS graph, floor/cycle/noncommutation, rational flatness; lag/first/risk/run arrays; nested events'),base);return elapsed

def seed_replay(packets,scores,trials,base):
 replay=base/'seed_replay';original_jobs=load(base/'jobs.json');jobs=[q for q in original_jobs if q['trial'] in trials];assert len(jobs)==len(trials);replay.mkdir(exist_ok=False);save('jobs.json',jobs,replay);tick=time.monotonic();node('worker704.cjs',replay/'jobs.json',replay/'packets.jsonl',START.timestamp()+CAP-RESERVE,timeout=clock(base.name+'_seed_replay_before'))
 got=rows(replay/'packets.jsonl');expected=[p for p in packets if p['trial'] in trials];assert got==expected,'whole seed packet/key replay'
 by={(r['trial'],r['id']):r for r in scores}
 for p in got:assert score(p)==by[p['trial'],p['id']],'seed replay row'
 elapsed=time.monotonic()-tick;save('SEED_REPLAY.json',dict(status='PASS',initial_directory_empty=True,source_key_null_streams_regenerated=True,trials=trials,distinct_blocks=len(trials),whole_packets_keys_rows=len(got),seconds=elapsed),base);return elapsed

def pilot(resume=False):
 clock('pilot_before');assert load(D/'COUNTER_FIXTURES.json')['status']=='PASS' and load(D/'SENSITIVITY.json')['status']=='PASS' and load(D/'LOCK_CONTROLS.json')['status']=='PASS';seal('PRE_PILOT_SEAL.json')
 trials=load(D/'ALLOCATIONS.json')['pilot'];base=G/'pilot'
 if resume:
  packets=rows(base/'packets.jsonl');tim=load(base/'packets.jsonl.TIMING.json');generation=sum(tim[k] for k in ('source','original','null'));allocation(packets,load(base/'jobs.json'))
 else:packets,generation=produce('pilot',trials,set(trials),base)
 # Execute the role-routing fault on complete legal generated objects, unchanged inputs.
 jobs=load(base/'jobs.json');routed=[]
 for t in trials:
  group=[p for p in packets if p['trial']==t];lookup={p['id']:p for p in group}
  routed.extend(lookup[{'EDGE_SUM':'EDGE_FOLD','EDGE_FOLD':'EDGE_SUM','EDGE_SUM_NULL':'EDGE_FOLD_NULL','EDGE_FOLD_NULL':'EDGE_SUM_NULL'}.get(p['id'],p['id'])] for p in group)
 try:allocation(routed,jobs)
 except AssertionError:pass
 else:raise AssertionError('undetected whole-packet same-trial role swap')
 save('WHOLE_PACKET_ROLE_FAULT.json',dict(status='DETECTED',legal_complete_objects=len(routed),inputs_changed=False,wrong_implementation='role router exchanges SUM/FOLD lookup on same trial',oracle='frozen allocation and key law/seed binding'))
 scores,measure_seconds=measure(packets,base);literal=slow_audit(packets,scores,trials,base);replay=seed_replay(packets,scores,trials[:8],base)
 tick=time.monotonic();report(scores,base,False);rebuild(rows(base/'rows.jsonl'),base,False);summary=time.monotonic()-tick
 sensitivity=load(D/'SENSITIVITY.json');tim=load(base/'packets.jsonl.TIMING.json');# scale actual production/null components independently
 forecast=tim['source']*16+tim['original']*16+tim['null']*4+measure_seconds*10+literal+replay+sensitivity['production_seconds']+sensitivity['independent_seconds']+300
 left=clock('pilot_checkpoint');safe=2*forecast+RESERVE<=CAP-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
 save('PILOT.json',dict(status='PASS' if safe else 'INCOMPLETE_TIME_FORECAST',blocks=16,originals=48,null_attempts=48,all9books=True,generation_seconds=generation,counter_seconds=measure_seconds,literal_seconds=literal,seed_replay_seconds=replay,summary_rebuild_seconds=summary,full_n256_2000draw_production_seconds=sensitivity['production_seconds'],full_n256_2000draw_independent_seconds=sensitivity['independent_seconds'],main_forecast_seconds=forecast,twice_forecast_plus_reserve=2*forecast+RESERVE,remaining_hard_seconds=left+RESERVE,forecast_gate=safe,ninety_minute_aim=dict(total_forecast_elapsed_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()+forecast,within_aim=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()+forecast<=5400),corner_zero_does_not_stop=True))
 if not safe:return
 seal('PRE_MAIN_SEAL.json')

def main():
 clock('main_before');assert load(D/'PILOT.json')['forecast_gate'];checkseal('PRE_MAIN_SEAL.json');alloc=load(D/'ALLOCATIONS.json');trials=alloc['main'];nulls=set(alloc['main_null']);base=G/'main';packets,generation=produce('main',trials,nulls,base);scores,measured=measure(packets,base);clock('main_generation_measurement_checkpoint')
 literal=slow_audit(packets,scores,trials[:16],base);replay=seed_replay(packets,scores,trials[:8],base);clock('main_physical_validation_checkpoint');tick=time.monotonic();report(scores,base,True);consumer=time.monotonic()-tick;clock('main_consumer_checkpoint');tick=time.monotonic();rebuild(rows(base/'rows.jsonl'),base,True);audit=time.monotonic()-tick;clock('main_independent_rebuild_checkpoint')
 save('CENSUS.json',dict(status='COMPLETE_DESCRIPTIVE',blocks=256,originals=768,null_attempts=192,null_successes=sum(p['control'] and p['status']=='SUCCESS' for p in packets),null_caps=sum(p['control'] and p['status']=='CAP' for p in packets),mathematical_eligibility=load(D/'PRIME_SCOPE.json')['N83_eligibility'],worker_threads=1,generation_seconds=generation,measurement_seconds=measured,literal_seconds=literal,seed_replay_seconds=replay,consumer_seconds=consumer,independent_rebuild_seconds=audit,bootstrap_draws=2000,raw_eye_reads=0,recovery_credit=0,unknown_readable_output_search=False))
if __name__=='__main__':{'pilot':pilot,'pilot_resume':lambda:pilot(True),'main':main}[sys.argv[1]]()
