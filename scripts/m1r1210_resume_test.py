"""Required checkpoint/SIGTERM/SIGKILL/resume test; real Eye opens forbidden."""
from m1r1210_bp_common import *
import signal
def main():
 clock('fallback_job_standin_test');state=G/('job_smoke_readonly1210'+os.environ.get('M1R1210_JOB_TEST_SUFFIX',''));logpath=G/f'logs/{state.name}.log';assert not(state/'PROGRESS.json').exists(),'Preserve prior smoke and choose an explicit new namespace'
 cmd=[PY,'-B','scripts/m1r1210_resume_job.py','--freeze',os.environ.get('M1R1210_JOB_TEST_FREEZE',str(ROOT/'results/m1red_1210_20261108/FREEZE_JOB1210.json')),'--state',str(state),'--smoke'];env=os.environ|dict(LONGJOB_WORKERS='1');owned=[];started=time.monotonic()
 def start(log):
  p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,env=env,cwd=ROOT);owned.append(p);return p
 def waitfor(pred,p,seconds=60):
  deadline=time.monotonic()+seconds
  while time.monotonic()<deadline:
   assert p.poll()is None,'Stand-in controller failed: '+logpath.read_text()
   if(state/'PROGRESS.json').exists():
    x=read(state/'PROGRESS.json')
    if pred(x):return x
   time.sleep(.1)
  raise RuntimeError('Stand-in test timeout')
 try:
  with logpath.open('w')as log:
   p=start(log);x=waitfor(lambda x:bool(x['active']),p);p.send_signal(signal.SIGTERM);assert p.wait(timeout=30)==0
   stopped=read(state/'PROGRESS.json');assert stopped['completed']and not stopped['active'];before={k:v['seal']for k,v in stopped['completed'].items()}
   p=start(log);x=waitfor(lambda x:x['phase']=='conditional_standin'and len(x['active'])==1 and all((state/f'calls/{t}.ready.json').exists()for t in x['active']),p);active=list(x['active']);p.kill();assert p.wait(timeout=10)==-signal.SIGKILL
   p=start(log);assert p.wait(timeout=90)==0,logpath.read_text()
   finished=read(state/'PROGRESS.json');assert finished['phase']=='complete'and finished['Eye_imports']==0
   assert all(finished['completed'][k]['seal']==v for k,v in before.items())
   seals={k:v['seal']for k,v in finished['completed'].items()};p=start(log);assert p.wait(timeout=30)==0
  end=read(state/'PROGRESS.json');launches=[json.loads(s)for s in(state/'launches.jsonl').read_text().splitlines()];counts=collections.Counter(x['tag']for x in launches)
  assert len(end['completed'])==17 and len(launches)==17 and all(n==1 for n in counts.values())
  assert all(end['completed'][k]['seal']==v for k,v in seals.items())
  resources=[read(state/f'calls/{tag}.resource.json')for tag in end['completed']];assert all(m['reaped']for m in resources)and not any(m['monitor_faults']for m in resources)
  dump('JOB_TEST_READONLY1210',dict(status='PASS',seconds=time.monotonic()-started,completed_calls=17,launches=17,max_numerical_workers=1,start_checkpoint=True,SIGTERM_checkpoint_resume=True,SIGKILL_controller_resume=True,active_at_SIGKILL=active,all_completed_seals_preserved=True,finished_restart_zero_new_launches=True,all_direct_children_reaped=True,monitor_faults=0,Eye_imports=0,real_Eye_opens_forbidden_by_audit_hook=True,no_owner_gate_credit=True,progress=pin(state/'PROGRESS.json'),result=pin(state/'RESULT.json'),log=pin(logpath),resources_peak_bytes=max(m['peak_rss_bytes']for m in resources)))
  print('JOB_TEST1206 PASS 17calls/17launches/0Eyeimports',flush=True)
 finally:
  for p in owned:
   if p.poll()is None:p.send_signal(signal.SIGTERM);p.wait(timeout=30)
if __name__=='__main__':main()
