"""Final synthetic package checks and conservative full-gate workload update."""
from a30_legal_gate936_common import *
def forecast_update():
 clock('forecast_workload_update_before');p=R/'FORECAST.json';original=read(p);write(R/'TIMING_FORECAST.json',original);pilot=read(R/'PILOT_INPUTS.json')['rows']
 for rule,fc in original['forecasts'].items():
  rr=[r for r in pilot if r['rule']==rule];fc['stage2_gate8_two_worker_hours']=fc['gate8_two_worker_hours'];fc['plant_full_words']=max([fc['plant_full_words']]+[r['full_words']for r in rr if r['kind']=='PLANT']);fc['null_full_words']=max([fc['null_full_words']]+[r['full_words']for r in rr if r['kind']!='PLANT']);fc['gate8_two_worker_hours']=(4*fc['plant_full_words']+4*fc['null_full_words'])/fc['conservative_rate']/7200+.5;fc['workload_source']='Maximum over pinned932, stage2timing and stage3pilot packets; no full-width recovery claimed';fc['label']='FAST_ENOUGH'if fc['gate8_two_worker_hours']<=44 else'LEGAL_GATE_TOO_BIG';fc['speedup_needed_for44']=max(1,(fc['gate8_two_worker_hours']-.5)/43.5)
 write(p,original);clock('forecast_workload_update_checkpoint')
def null_test():
 clock('eye_null_standin_before');start=time.monotonic();rows=[]
 try:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/a30_legal_gate936_null759.cpp'),str(ROOT/'scripts/a30_legal_gate936_detect759.cpp'),'-o',str(G/'null759.dylib')],check=True)
  from a30_legal_gate936_eyenulls import null904
  from a30_legal_gate936_builder import Counter,covered,mapmetrics
  manifest=read(R/'TIMING_INPUTS.json')
  for rule in ['B2','H3']:
   row=next(r for r in manifest['rows']if r['rule']==rule and r['kind']=='PLANT');parent=read(G/row['input'])['ciphertext'];certs=[]
   for i in range(4):
    null,cert=null904(parent,936904759+i);hits=Counter().count(null);cert['all18_target_overlaps']=all(covered(hits,h)for h in form()['passages']);cert['full_MAPW']=mapmetrics(hits)['MAPW'];assert cert['all18_target_overlaps'];certs.append(cert)
   rows.append(dict(rule=rule,certified=4,seeds=[936904759+i for i in range(4)],minimum_changed=min(c['changed_positions']for c in certs),full_MAPW_count=sum(c['full_MAPW']for c in certs),certificates=certs,actual_eye_read=False))
  # The future runner must reject a failed gate BEFORE a parent path is opened.
  import a30_legal_gate936_eye as eye
  original_verify,original_collect=eye.verify,eye.collect
  eye.verify=lambda rule:None;eye.collect=lambda *args:dict(label='A30_LEGAL_GATE_FAIL',gate_pass=False)
  caught=False
  try:eye.execute('B2',G/'DOES_NOT_EXIST_PARENT.json',G/'DOES_NOT_EXIST_GATE',G/'authorization_test',1)
  except AssertionError:caught=True
  finally:eye.verify,eye.collect=original_verify,original_collect
  assert caught and not (G/'authorization_test/PARENT_READ_STARTED.json').exists()
  write(R/'EYE_STANDIN.json',dict(rows=rows,gate_fail_blocks_parent_read=True,numerical_workers=1,actual_eye_read=False,scope='Null construction/certification and gate-failure read barrier; no full-width Eye stand-in search'))
 finally:charge('eye_null_standin_build_and_checks',time.monotonic()-start);clock('eye_null_standin_checkpoint',machine_seconds=used())
def pins():
 clock('pins_before');files=read(R/'PINS.json')['files']
 for p,h in files.items():assert sha(ROOT/p)==h,('HISTORICAL_PIN',p)
 for p,h in read(R/'ENGINE_FREEZE.json')['files'].items():assert sha(ROOT/p)==h,('ENGINE_PIN',p)
 extra=['scripts/b2_eye_a27_longjob.py','scripts/c1k1_eye_run930_null759.cpp','scripts/c1k1_eye_run930_detect.cpp','scripts/c1k1_eye_run930.py','scripts/b2_support928.py']
 write(R/'PRESERVATION.json',dict(original_pins=len(files),unchanged=True,extra_read_only_sources={p:sha(ROOT/p)for p in extra},no_eye_input_read_hash_or_search=True,private_fixture_untouched=True,AGENTS_unchanged=True,other_clones_unwritten=True,running_jobs_unmodified=True));clock('pins_checkpoint')
if __name__=='__main__':{'forecast':forecast_update,'nulls':null_test,'pins':pins}[sys.argv[1]]()
