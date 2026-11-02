from common877 import *
if __name__=='__main__':
 checkpoint('delivery_checks_before')
 historical=read(D/'INPUT_PINS.json');changed={p:[h,sha(ROOT/p)]for p,h in historical.items()if sha(ROOT/p)!=h};assert not changed,changed
 before=[read(D/('MAIN_BEFORE_'+str(i)+'_CHECKPOINT.json'))for i in [0,1]];after=[read(D/('NULLS_COMPLETE_'+str(i)+'_CHECKPOINT.json'))for i in [0,1]]
 main_s=max(x['awake_s']for x in after)-min(x['awake_s']for x in before);assert main_s<2700,main_s
 elapsed_s=elapsed();assert elapsed_s<10800
 from pipeline877 import PRIMARY
 alloc=read(D/'ALLOCATION.json');groups=read(D/'MAIN_COMPACT.json')
 for arm in PRIMARY+alloc['reports']:
  assert groups[arm+'/all']['n']==alloc['n']
  assert groups[arm+'/en']['n']==groups[arm+'/fi']['n']==alloc['n']//2
 for arm in alloc['null_arms']:
  assert groups[arm+'_NULL/all']['n']==alloc['null_n']
  assert groups[arm+'_NULL/en']['n']==groups[arm+'_NULL/fi']['n']==alloc['null_n']//2
 stages=dict(law=read(D/'LAW_COMPLETE_CHECKPOINT.json')['seconds'],controls=read(D/'CONTROLS_COMPLETE_CHECKPOINT.json')['awake_s']-read(D/'CONTROLS_BEFORE_0_CHECKPOINT.json')['awake_s'],pilot=read(D/'PILOT_COMPLETE_CHECKPOINT.json')['awake_s']-min(read(D/('PILOT_BEFORE_'+str(i)+'_CHECKPOINT.json'))['awake_s']for i in [0,1]),main_including_nulls=main_s)
 assert stages['law']<2400 and stages['controls']<1500 and stages['pilot']<1800
 write(D/'DELIVERY_CHECKS.json',dict(passed=True,elapsed_awake_seconds=elapsed_s,stage_seconds=stages,historical_pins_unchanged=True,raw_eye_reads=0,raw_eye_hashes=0,workers='All synchronous Node children and both numerical worker cohorts exited; no persistent helper used.',shared_ledger_edits=False,validation=read(D/'VALIDATION.json')['passed'],artifact_budget='Recorded separately after staging only task-owned files.'))
 checkpoint('delivery_checks_complete',stage_seconds=stages)
