"""Synthetic crash-window check: adopt a completed uncheckpointed output."""
from cj1220_common import *
from cj1220_job import atomic

def main():
 guard('stage2_before_orphan_resume_check',30)
 test=read(R/'RESUME_TEST1220.json');assert test['status']=='PASS'
 p=G/'testjob/state/CHECKPOINT.json';s=read(p);assert len(s['rows'])==6
 previous_attempts=s['attempts'].copy();del s['rows']['test_0'];atomic(p,s)
 resources={str(q):pin(q)for q in (G/'testjob/logs').glob('*.resource.json')}
 env=os.environ.copy();env['LONGJOB_WORKERS']='1'
 with (G/'logs/rehearsal_orphan.log').open('w')as log:
  subprocess.run([PY,'-B','scripts/cj1220_job.py','--synthetic','--resume'],stdout=log,stderr=subprocess.STDOUT,env=env,check=True,timeout=30)
 after=read(p);assert len(after['rows'])==6 and after['attempts']==previous_attempts
 assert resources=={str(q):pin(q)for q in (G/'testjob/logs').glob('*.resource.json')}
 test.update(orphan_completed_output_adopted_without_solver=True,orphan_check_resources_and_attempts_unchanged=True,checkpoint=pin(p),result=pin(G/'testjob/state/RESULT.json'))
 write(R/'RESUME_TEST1220.json',test)
 clock('stage2_orphan_resume_check_pass')
 checkpoint('stage2 completed orphan output adopted with no new solver call')

if __name__=='__main__':main()
