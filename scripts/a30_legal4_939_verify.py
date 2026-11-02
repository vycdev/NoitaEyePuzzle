"""Workload maxima, unchanged original pins and synthetic future-read barriers."""
from a30_legal4_939_common import *
def forecast_update():
 clock('forecast_update_before');t=time.monotonic();fc=read(R/'FORECAST.json');write(R/'TIMING_FORECAST.json',fc);pilot=read(R/'PILOT_INPUTS.json')['rows'];setup=read(G/'source_precheck_discarded/FORECAST.json')['forecasts']
 for rule,f in fc['forecasts'].items():
  rr=[r for r in pilot if r['rule']==rule];f['timing_only_hours']=f['gate8_two_worker_hours'];f['plant_full_words']=max([f['plant_full_words'],setup[rule]['plant_full_words']]+[r['full_words']for r in rr if r['kind']=='PLANT']);f['null_full_words']=max([f['null_full_words'],setup[rule]['null_full_words']]+[r['full_words']for r in rr if r['kind']!='PLANT']);f['gate8_two_worker_hours']=(4*f['plant_full_words']+4*f['null_full_words'])/f['conservative_rate']/7200+.5;f['label']='FAST_ENOUGH'if f['gate8_two_worker_hours']<=44 else'LEGAL_GATE_TOO_BIG';f['speedup_needed_for44']=max(1,(f['gate8_two_worker_hours']-.5)/43.5);f['workload_source']='Maximum over fresh disjoint timing/pilot AND discarded source-preflight timing, latter only a conservative planning guard';f['rate_source']='Slowest of16 final-engine shards on disjoint source, divided1.5';f['dominant_search_part']='Full legal-reader decode of warmup-surviving stable-route keyword/affine tuples'
 write(R/'FORECAST.json',fc)
 old=read(G/'speed_v1/FORECAST.json')['forecasts'];mid=read(G/'source_precheck_discarded/FORECAST.json')['forecasts'];write(R/'SPEED_REPAIR.json',dict(initial=old,after_speed_same_packets=mid,old_engine_sha256=sha(G/'speed_v1/engine.cpp'),final_engine_sha256=sha(ROOT/'scripts/a30_legal4_939_engine.cpp'),controls_repeated=True,all_old_timings_charged=True,no_pilot_solve_before_final_freeze=True,source_precheck='Old timings have no independent-source scientific credit; maximum workloads retained only conservatively'))
 charge('forecast_update',time.monotonic()-t);clock('forecast_update_checkpoint')
def null_test():
 clock('future_eye_barrier_before');start=time.monotonic();rows=[]
 try:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/a30_legal4_939_null759.cpp'),str(ROOT/'scripts/a30_legal4_939_detect759.cpp'),'-o',str(G/'null759.dylib')],check=True)
  from a30_legal4_939_eyenulls import null904
  from a30_legal4_939_builder import Counter,covered,mapmetrics
  manifest=read(R/'TIMING_INPUTS.json')
  for rule in RULES:
   if read(R/'PILOT.json')['labels'][rule]!='LEGAL_GATE_READY':continue
   row=next(r for r in manifest['rows']if r['rule']==rule and r['kind']=='PLANT');parent=read(G/row['input'])['ciphertext'];certs=[]
   for seed in [939904759,939904760,939904761,939904762]:
    packet,cert=null904(parent,seed);hits=Counter().count(packet);cert['all18_target_overlaps']=all(covered(hits,h)for h in form()['passages']);assert cert['all18_target_overlaps'];cert['full_MAPW_report_only']=mapmetrics(hits)['MAPW'];certs.append(cert)
   rows.append(dict(rule=rule,certificates=certs,certified=4,minimum_changed=min(c['changed_positions']for c in certs)))
  import a30_legal4_939_eye as eye
  old_verify,old_collect=eye.verify,eye.collect;eye.verify=lambda rule:None;eye.collect=lambda *a:dict(label='A30_LEGAL_GATE_FAIL',gate_pass=False)
  try:
   for rule in RULES:
    caught=False
    try:eye.execute(rule,G/'ABSENT_PARENT.json',G/'ABSENT_GATE',G/f'barrier/{rule}',1)
    except AssertionError:caught=True
    assert caught and not(G/f'barrier/{rule}/PARENT_READ_STARTED.json').exists()
  finally:eye.verify,eye.collect=old_verify,old_collect
  write(R/'EYE_STANDIN.json',dict(rows=rows,failed_gate_blocks_parent_read_all_rules=True,actual_eye_read=False,scope='Synthetic904/759certificate construction and failed-gate read barriers only; no Eye or full-width stand-in fitting'))
 finally:charge('future_eye_synthetic_barrier',time.monotonic()-start);clock('future_eye_barrier_checkpoint',machine_seconds=used())
def pins():
 pins=read(R/'PINS.json');assert all(sha(ROOT/p)==h for p,h in pins['files'].items());write(R/'PINS_UNCHANGED.json',dict(label='PASS',files=len(pins['files']),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
if __name__=='__main__':{'forecast':forecast_update,'null_test':null_test,'pins':pins}[sys.argv[1]]()
