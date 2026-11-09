"""Own-child SIGTERM/restart rehearsal using synthetic pilot inputs only."""
from cj1220_common import *
import signal

def main():
 guard('stage2_before_resume_rehearsal',600)
 assert not (G/'testjob/state/CHECKPOINT.json').exists()
 started=time.monotonic();log=(G/'logs/rehearsal_first.log').open('w')
 env=os.environ.copy();env['LONGJOB_WORKERS']='1'
 child=subprocess.Popen([PY,'-B','scripts/cj1220_job.py','--synthetic','--resume'],stdout=log,stderr=subprocess.STDOUT,env=env)
 until=time.monotonic()+150;last=0
 while time.monotonic()<until and child.poll()is None:
  time.sleep(1)
  if time.monotonic()-last>55:clock('rehearsal_first_running');last=time.monotonic()
 child.send_signal(signal.SIGTERM);rc=child.wait(timeout=15);log.close();assert rc==143,rc
 p=G/'testjob/state/CHECKPOINT.json';before=read(p);done=set(before['rows']);assert done
 oldresources={str(q):pin(q)for q in (G/'testjob/logs').glob('*.resource.json')}
 print(json.dumps(dict(event='own_job_terminated',finished_ids=sorted(done),returncode=rc)),flush=True)
 guard('stage2_before_restarted_synthetic_child',600)
 log=(G/'logs/rehearsal_resume.log').open('w');child=subprocess.Popen([PY,'-B','scripts/cj1220_job.py','--synthetic','--resume'],stdout=log,stderr=subprocess.STDOUT,env=env)
 try:
  while child.poll()is None:
   time.sleep(1)
   if time.monotonic()-last>55:clock('rehearsal_resumed_running');last=time.monotonic()
   assert time.monotonic()-started<900,'REHEARSAL_BUDGET'
  assert child.returncode==0
 finally:
  if child.poll()is None:child.terminate();child.wait(timeout=15)
  log.close()
 after=read(p);result=read(G/'testjob/state/RESULT.json');assert result['completed']==6 and result['phase']=='FINISHED'
 assert all(after['rows'][k]==before['rows'][k]and after['attempts'][k]==before['attempts'][k]for k in done)
 assert all(pin(Path(q))==e for q,e in oldresources.items())
 assert all(read(q)['reaped']for q in (G/'testjob/logs').glob('*.resource.json'))
 write(R/'RESUME_TEST1220.json',dict(status='PASS',synthetic_only=True,terminated_own_job_after_seconds=150,first_returncode=rc,finished_before_restart=sorted(done),finished_after_restart=sorted(after['rows']),no_finished_calls_repeated=True,prior_finished_rows_attempts_and_resource_digests_unchanged=True,total_seconds=time.monotonic()-started,all_own_native_children_reaped=True,checkpoint=pin(p),result=pin(G/'testjob/state/RESULT.json'),Eye_bytes_read=False))
 clock('stage2_resume_test_complete');checkpoint('stage2 synthetic kill and resume test passes without repeated finished calls')

if __name__=='__main__':main()
