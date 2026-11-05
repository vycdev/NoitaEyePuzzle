"""Unsubmitted serial puzzle job: four complete null passes then parent.
The historical replay mode exercises this same signal-forwarding controller.
"""
from m69r1059_audit import *
import os,signal,argparse
active=None;stopping=False

def stop(signum,frame):
 global stopping
 stopping=True
 if active is not None and active.poll()is None:active.terminate()

def child(command,environment):
 global active
 active=subprocess.Popen(command,cwd=ROOT,env=environment)
 try:rc=active.wait()
 finally:
  if active.poll()is None:active.terminate();active.wait(timeout=30)
  active=None
 if stopping:raise SystemExit(0)
 if rc:raise SystemExit(rc)

def main():
 from m69r1059_tail_admission import preflight
 ap=argparse.ArgumentParser();ap.add_argument('--replay-list',type=Path);ap.add_argument('--workdir',type=Path);args=ap.parse_args()
 signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
 pkg,manifest=preflight();env=dict(os.environ,LONGJOB_WORKERS='1',PYTHONDONTWRITEBYTECODE='1')
 # Full immutable menu authentication once per controller invocation.
 for x in manifest['shards']:assert sha(ROOT/x['path'])==x['sha256']
 if args.replay_list:
  assert args.workdir is not None
  child([sys.executable,'-B','scripts/m69r1059_tail_runner.py','--replay-list',str(args.replay_list),'--workdir',str(args.workdir)],env);return
 controls=read(R/'TAIL_CONTROLS1059.json');assert controls['status']=='PASS'
 base=G/'tail_production';base.mkdir(exist_ok=True);caps=0
 for phase in ['null0','null1','null2','null3','parent']:
  for i in range(len(manifest['shards'])):
   if stopping:raise SystemExit(0)
   work=base/phase/str(i);result=work/'RESULT.json'
   if result.exists():
    state=read(work/'STATE.json');z=read(result)
    assert state['manifest_sha256']==sha(R/'TAIL_PACKAGE1059.json')and state['plan_sha256']==z['plan_sha256']
    if z['emitted_keys_and_texts']or z['failed_control']:raise RuntimeError('STOPPED_KEY_OR_CONTROL')
    if z['status']in ['EYE_EMPTY','MENU_FINISHED_WITH_UNKNOWN_CAPS']:
     if phase!='parent'and z['status']!='EYE_EMPTY':raise RuntimeError('NULL_CAP')
     caps+=z['caps'];continue
   env.update(M69R1059_PHASE=phase,M69R1059_SHARD=str(i))
   child([sys.executable,'-B','scripts/m69r1059_tail_runner.py','--resume','--workdir',str(work)],env)
   z=read(result)
   if z['status']not in ['EYE_EMPTY','MENU_FINISHED_WITH_UNKNOWN_CAPS']:raise RuntimeError('CHECKPOINT_OR_CANDIDATE_STOP')
   if phase!='parent'and z['status']!='EYE_EMPTY':raise RuntimeError('NULL_NOT_EMPTY')
   caps+=z['caps'];write(base/'DRIVER.json',dict(completed_phase=phase,completed_shard=i,shards=len(manifest['shards']),last_result_sha256=sha(result)))
 write(base/'FINISH.json',dict(status='EYE_PARTIAL'if caps else'EYE_EMPTY',completed_calls=manifest['all_calls'],parent_caps=caps,legal_keys=0,all_four_null_passes_empty=True))
if __name__=='__main__':main()
