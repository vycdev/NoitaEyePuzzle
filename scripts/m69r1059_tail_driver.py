"""Unsubmitted resumable serial puzzle job: four complete null passes then parent."""
from m69r1059_audit import *
import os

def main():
 from m69r1059_tail_admission import preflight
 pkg,manifest=preflight();controls=read(R/'TAIL_CONTROLS1059.json');assert controls['status']=='PASS'
 # Full immutable menu authentication once per controller invocation.
 for x in manifest['shards']:assert sha(ROOT/x['path'])==x['sha256']
 base=G/'tail_production';base.mkdir(exist_ok=True);env=dict(os.environ,LONGJOB_WORKERS='1',PYTHONDONTWRITEBYTECODE='1')
 for phase in ['null0','null1','null2','null3','parent']:
  for i in range(len(manifest['shards'])):
   work=base/phase/str(i);result=work/'RESULT.json'
   if result.exists():
    z=read(result)
    if z['status']=='EYE_EMPTY':continue
    if z['emitted_keys_and_texts']or z['failed_control']:raise RuntimeError('STOPPED_KEY_OR_CONTROL')
    if z['status']=='MENU_FINISHED_WITH_UNKNOWN_CAPS':
     if phase!='parent':raise RuntimeError('NULL_CAP')
     continue
   env.update(M69R1059_PHASE=phase,M69R1059_SHARD=str(i))
   cp=subprocess.run([sys.executable,'-B','scripts/m69r1059_tail_runner.py','--resume','--workdir',str(work)],cwd=ROOT,env=env)
   if cp.returncode:raise SystemExit(cp.returncode)
   z=read(result)
   # Durable capped parent calls are not retried. Null cap/key stops all phases.
   if z['status']not in ['EYE_EMPTY','MENU_FINISHED_WITH_UNKNOWN_CAPS']:raise RuntimeError('CHECKPOINT_OR_CANDIDATE_STOP')
   if phase!='parent'and z['status']!='EYE_EMPTY':raise RuntimeError('NULL_NOT_EMPTY')
   write(base/'DRIVER.json',dict(completed_phase=phase,completed_shard=i,shards=len(manifest['shards']),last_result_sha256=sha(result)))
if __name__=='__main__':main()
