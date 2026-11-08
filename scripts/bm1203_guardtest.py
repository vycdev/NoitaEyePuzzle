"""Stand-in publication/resume guard controls; real Eye opens forbidden."""
import types
import bm1203_checked_job as guard
from bm1203_common import *
def main():
 forbidden={(ROOT/p).resolve()for p in ['generated/cd1186/inputs/eye_cached.json','data/derived/messages.json']}
 def audit(event,args):
  if event=='open'and isinstance(args[0],(str,bytes,os.PathLike)):assert Path(os.fsdecode(args[0])).resolve()not in forbidden
 sys.addaudithook(audit)
 base=G/('publication_guard_standin'+os.environ.get('BM_GUARD_TEST_SUFFIX',''));base.mkdir(exist_ok=True);guard.R=base
 guard.dump=lambda n,x:write(base/(n+'.json'),x)
 guard.checkpoint=lambda label:None
 real_run=guard.subprocess.run;calls=[]
 guard.subprocess.run=lambda *a,**k:types.SimpleNamespace(returncode=0)
 guard._original_eye=lambda self,cfg:calls.append(cfg['name'])
 rows=[]
 try:
  for good in [True,False]:
   name='standin_good'if good else'standin_unpublished';write(base/f'gate_{name}_RESULT.json',dict(status='STANDIN_PASS',no_gate_credit=True))
   fake=types.SimpleNamespace(s=dict(designs={name:dict(gate=dict(status='PASS'))}),p=base,a=types.SimpleNamespace(freeze=R/'DECODER_FREEZE1203.json'))
   reads=[0]
   def published(path):
    reads[0]+=1;return good and reads[0]>=2
   guard.published=published
   before=len(calls)
   try:result=guard.checked_eye(fake,dict(name=name))
   except RuntimeError:
    assert not good and len(calls)==before;rows.append(dict(case=name,unpublished_freeze_blocks_Eye_phase=True,Eye_imports=0))
   else:
    assert good and result is None and calls[-1]==name;rows.append(dict(case=name,publish_resume_recheck_before_standin_phase=True,Eye_imports=0))
  # Resource faults are not readable-output null controls. The frozen
  # native solver and success thresholds are unchanged by this stricter guard.
  for reason,expect in [('EXIT','PASS'),('TIME','PASS'),('CHILD_ERROR','FAIL'),('MONITOR_FAULT','FAIL'),('LOST_WATCHDOG','FAIL')]:
   name='resource_'+reason
   guard._original_synthetic=lambda *args:dict(status='PASS',plant_successes=3,owner_gate_credit=True,null_grades=[dict(success=True)for _ in range(4)])
   completed={f'gate_{name}_{i}_null':dict(seal=dict(resource_reason=reason))for i in range(4)}
   fake=types.SimpleNamespace(s=dict(completed=completed),p=base)
   result=guard.checked_synthetic(fake,dict(name=name),'gate')
   assert result['status']==expect and result['marginal']==(expect=='PASS')
   rows.append(dict(case=name,status=expect,gate_credit=0,standin_only=True,Eye_imports=0))
  assert len(calls)==1
 finally:guard.subprocess.run=real_run
 dump('PUBLISH_GUARD_TEST1203',dict(status='PASS',rows=rows,real_Eye_opens_forbidden=True,Eye_imports=0,native_calls=0,publication_wrapper=pin(ROOT/'scripts/bm1203_checked_job.py'),scientific_job_unchanged=pin(ROOT/'scripts/bm1203_job.py')))
 print('PUBLISH_GUARD_TEST PASS, 0Eyeimports',flush=True)
if __name__=='__main__':main()
