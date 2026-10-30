"""No outcome-selected retries; sequential requested cohorts and full regeneration."""
from common import *
from saved_vector import read_json
from compare_reconstruction import compare_runs
clock('Stage4 before exactly three independent main cohorts')
assert load('PILOT_GATE.json')['status']=='PASS'
selectors=load('MAIN_SELECTORS_FROZEN.json');assert len(selectors['cohorts'])==3
statuses=[]
for sel in selectors['cohorts']:
 c=sel['cohort'];clock(c+' before original and regeneration stage')
 try:
  for suffix in ['', '_reconstruction']:
   out=CODE/'generated'/(c+suffix);out.mkdir();e=env();e['K0_OUTPUT_DIR']=str(out)
   with (out/'controller.log').open('x') as f:
    subprocess.run([sys.executable,'-B',str(CODE/'run_cohort.py'),c,str(sel['training_base']),str(sel['test_base']),str(sel['bootstrap_base'])],env=e,cwd=ROOT,stdout=f,stderr=f,check=True,timeout=max(1,clock(c+suffix+' launch')['remaining_seconds']-1800))
  audit=compare_runs(CODE/'generated'/c,CODE/'generated'/(c+'_reconstruction'));save(c.upper()+'_RECONSTRUCTION.json',audit)
  result=read_json(CODE/'generated'/c/'RESULT.json');save(c.upper()+'_RESULT.json',result)
  statuses.append(dict(cohort=c,status='COMPLETE',controls=result['controls'],verdict=result['eye']['verdict']))
 except Exception as error:
  statuses.append(dict(cohort=c,status='FAILED_NO_RETRY',error=repr(error)));save(c.upper()+'_FAILURE.json',statuses[-1])
 clock(c+' original and regeneration checkpoint')
save('MAIN_STATUS.json',dict(cohorts=statuses,no_retry=True))
clock('Stage4 three cohort checkpoint')
