"""One bounded740 study. Every natural stage has a prior control seal."""
import sys
sys.dont_write_bytecode=True
from common740 import *
from study740 import *
from power740 import power
from controls740 import primitives

def checkseal(name):
 for q in load(P/name)['files']:assert pin(q['path'])==q,q['path']
def seal(name,extra=()):
 paths=[p for p in sorted(P.iterdir()) if p.suffix in ('.py','.cjs') or p.name in ('THEORY.md','PROTOCOL.json','CONTROL_CHECKLIST.json','CONTROLS.json','AUTHENTICATION.json','LEGALITY.json','KEY_SIZE.json')]+list(extra)
 save(name,{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':[pin(x) for x in paths]})
def do_stage2_completion():
 clock('stage2_power_rehearsal_before');assert load(P/'CONTROL_CHECKLIST.json')['status']=='PASS'
 from boundaries740 import run as boundaries
 boundaries()
 result=power(2,True)
 c=load(P/'CONTROL_CHECKLIST.json');c['items']['whole_rule_power_entrypoint']={'class':'VERDICT','status':'DONE','receipt':'POWER_REHEARSAL.json','done_before_first_natural_block':True};c['items']['primitive_floor_occupancy_Q_E_boundaries']={'class':'VERDICT','status':'DONE','receipt':'PRIMITIVE_BOUNDARIES.json','done_before_first_natural_block':True};c['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save('CONTROL_CHECKLIST.json',c)
 # Record every repository module actually imported by the score/slow counter path, exact-path only.
 files=[]
 for name,m in sorted(sys.modules.items()):
  f=getattr(m,'__file__',None)
  if not f:continue
  q=pathlib.Path(f).resolve()
  if q.suffix=='.py' and q.is_relative_to(ROOT) and q.is_file():
   assert not any(x in str(q) for x in ('sparse_solver','cage_frame','/scratch/'))
   files.append({'module':name,**pin(q)})
 save('PYTHON_MODULE_AUTHENTICATION.json',{'status':'PASS','files':files,'note':'Only modules actually imported, no broad result or scratch scan; no raw Eye loader called'})
 seal('PRE_NATURAL_SEAL.json',extra=[P/'PYTHON_MODULE_AUTHENTICATION.json',P/'POWER_REHEARSAL.json'])
 clock('stage2_final_checkpoint');assert (datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-30T16:51:09.295677+00:00')).total_seconds()<=2400

def stage3():
 clock('stage3_before');start=time.monotonic();checkseal('PRE_NATURAL_SEAL.json')
 # Exclusive first-natural marker and seal precede the producer invocation.
 with (P/'FIRST_NATURAL_BLOCK.json').open('x') as f:json.dump({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stage':'excluded32blockpilot','seal':pin(P/'PRE_NATURAL_SEAL.json')},f,indent=2)
 rows,receipt=generate('pilot',32,32);t=time.monotonic();report(rows,primitives(power_lower=0));tables_sec=time.monotonic()-t
 t=time.monotonic();resamples(rows);resample_sec=time.monotonic()-t
 ids=[q['trial'] for q in load(G/'pilot/jobs.json')][:16];t=time.monotonic();validation=audit('pilot',ids);audit_sec=time.monotonic()-t;save('PILOT_VALIDATION.json',validation)
 empty=G/'pilot_empty_rebuild';t=time.monotonic();rebuild(rows,primitives(power_lower=0),empty);rebuild_sec=time.monotonic()-t
 clock('stage3_pilot_checkpoint')
 t=time.monotonic();pw=power(40);psec=time.monotonic()-t;clock('stage3_power_checkpoint')
 # Pilot includes all6 nulls at all32 blocks, a conservative main extrapolation.
 scale=1024/32;components={'production':receipt['worker_seconds']*scale,'independent_physical':receipt['components_seconds']['independent_physical']*scale,'null_checks':receipt['components_seconds']['null_check']*scale,'all_counter_score':receipt['components_seconds']['score_all_counters']*scale,'tables':tables_sec,'resamples':resample_sec,'slow16_seed8':audit_sec,'empty_rebuild':rebuild_sec}
 forecast=2*sum(components.values())+120;available=min(6600,clock('stage3_allocation_before'))
 attempts=[{'dose_blocks':1024,'drop':[],'doubled_forecast_seconds':forecast}]
 dose_n=1024;drop=[]
 if forecast>available:
  dose_n=512
  # The3 dose originals lose half their blocks; all512 null blocks remain. Conservatively reduce only original physical/score shares.
  ratio=(3*1024+3*512+6*512)/(6*1024+6*512);forecast=2*(sum(components.values())*ratio)+120;attempts.append({'dose_blocks':512,'drop':[],'doubled_forecast_seconds':forecast})
 if forecast>available:
  attempts.append({'dose_blocks':512,'drop_K0_SPARSE':'alreadyNOT_BUILT','doubled_forecast_seconds':forecast})
  drop=['IRREG_8_1'];ratio=5/6;forecast=(forecast-120)*ratio+120;attempts.append({'dose_blocks':512,'drop':drop,'doubled_forecast_seconds':forecast})
 allocation={'status':'PASS' if forecast<=available else 'FORECAST_STOP','components_single_forecast_seconds':components,'doubled_forecast_seconds':forecast,'available_stage4_seconds':available,'all_frozen_shrink_attempts':attempts,'dose_blocks':dose_n,'drop':drop,'primary_blocks':1024,'own_null_blocks_each':512,'pilot_through_every_consumer':True,'power':pw['passes80'],'power_qualification_lower':pw['qualification_power_lower'],'stage3_seconds':time.monotonic()-start,'power_seconds':psec}
 save('ALLOCATION.json',allocation);save('PILOT.json',{'receipt':receipt,'tables_seconds':tables_sec,'resample_seconds':resample_sec,'audit_seconds':audit_sec,'empty_rebuild_seconds':rebuild_sec,'all32excluded':True})
 assert time.monotonic()-start<=1500,'Stage3 time limit'
 clock('stage3_checkpoint');seal('MAIN_FREEZE.json',extra=[P/'POWER.json',P/'ALLOCATION.json'])
 return allocation

def stage4(allocation):
 if allocation['status']!='PASS':save('FORECAST_STOP.json',allocation);return
 clock('stage4_before');start=time.monotonic();checkseal('MAIN_FREEZE.json')
 rows,receipt=generate('main',1024,allocation['dose_blocks'],allocation['drop']);r=load(P/'REPAIR_ACCOUNTING.json');pr=primitives(wrong_value_logic_fixes=len(r['wrong_value_logic_fixes']),power_lower=load(P/'POWER.json')['qualification_power_lower'])
 z=report(rows,pr);resamples(rows);save('RESULT_STATE.json',pr);clock('stage4_tables_checkpoint')
 ids=[q['trial'] for q in load(G/'main/jobs.json')][:16];validation=audit('main',ids);save('VALIDATION.json',validation);clock('stage4_validation_checkpoint')
 rb=rebuild(list(stream(G/'main/rows.jsonl')),pr,G/'main_empty_rebuild');save('REBUILD.json',rb);checkseal('MAIN_FREEZE.json')
 save('STAGE4.json',{'status':'COMPLETE','seconds':time.monotonic()-start,'verdict':z['verdict'],'dose_label':z['dose_label'],'weights':z['weights'],'rows':len(rows),'all_sealed_pins_preserved':True});clock('stage4_checkpoint');assert time.monotonic()-start<=6600

if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='stage2':do_stage2_completion()
 elif mode=='stage3':stage3()
 elif mode=='stage4':stage4(load(P/'ALLOCATION.json'))
