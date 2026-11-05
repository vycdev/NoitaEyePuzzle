"""Actual one-worker kill/resume test, measured pricing and unsubmitted drafts."""
from jq1082_common import *
import shutil
IDS=['M69-03','M69-10','M69-04']
def wait_owned(p,deadline,loglabel):
 while p.poll()is None:
  remaining=(deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()
  if remaining<=0:
   p.terminate()
   try:p.wait(timeout=55)
   except subprocess.TimeoutExpired:p.kill();p.wait()
   raise TimeoutError('STAGE3_TIME_LIMIT_OWN_TEST_CHECKPOINTED')
  try:p.wait(timeout=min(40,remaining))
  except subprocess.TimeoutExpired:
   z=read(G/'m69_test/PROGRESS.json')if(G/'m69_test/PROGRESS.json').exists()else{}
   clock('stage3_test_progress',phase=loglabel,machines=z.get('machines',{}))
 assert p.returncode==0,('OWN_TEST_FAILED',loglabel,p.returncode)
def main():
 clock('stage3_before');status('stage3_before');assert read(R/'PINS1082.json')['groups']['m69']['status']=='PASS'
 base=G/'m69_test';deadline=START+dt.timedelta(minutes=180);env=dict(os.environ,LONGJOB_WORKERS='1')
 command=[PY,'-B','scripts/jq1082_m69.py','--base',str(base),'--test-end',str(2**22)]
 began=time.monotonic()
 with(G/'kill_test_first.log').open('w')as log:
  p=subprocess.Popen(command+['--pause-after','1'],stdout=log,stderr=log,env=env)
  try:
   while not(base/'PAUSED_FOR_KILL.json').exists():
    assert p.poll()is None,('TEST_EXITED_BEFORE_KILL',p.returncode)
    assert dt.datetime.now(dt.timezone.utc)<deadline,'STAGE3_TIME_LIMIT'
    if any(base.glob('KEY_SEAL_*.json')):raise RuntimeError('KEY_SEALED_REQUIRES_STAGE5')
    try:p.wait(timeout=10)
    except subprocess.TimeoutExpired:pass
   saved={str(p.relative_to(base)):sha(p)for p in sorted(base.glob('M69-*/**/chunk_*.json'))};assert saved
   inputs={str(p.relative_to(base)):sha(p)for p in sorted(base.glob('M69-*/INPUTS.json'))}
   paused=read(base/'PAUSED_FOR_KILL.json');p.kill();p.wait(timeout=10);killed_rc=p.returncode
  finally:
   if p.poll()is None:p.terminate();p.wait(timeout=55)
 first_seconds=time.monotonic()-began
 with(G/'kill_test_resume.log').open('w')as log:
  p=subprocess.Popen(command,stdout=log,stderr=log,env=env)
  wait_owned(p,deadline,'resume')
 for rel,h in saved.items():assert sha(base/rel)==h,('REPEATED_OR_REWRITTEN_FINISHED_CHUNK',rel)
 for rel,h in inputs.items():assert sha(base/rel)==h
 result=read(base/'RESULT.json');assert result['status']=='TEST_COMPLETE'and not result['keys']
 assert all(x['eye_seeds']==2**22 and all(n['complete']and not n['keys']for n in x['nulls'])for x in result['machines'].values())
 test=dict(status='PASS',workers=1,signal='SIGKILL to this own paused controller; all own numerical children already returned',killed_returncode=killed_rc,paused=paused,completed_chunks_before_kill=len(saved),preserved_completed_hashes=saved,completed_chunks_repeated=0,first_seconds=first_seconds,total_test_wall_seconds=time.monotonic()-began,scope_end=2**22,result=pin(base/'RESULT.json'),program=pin(ROOT/'scripts/jq1082_m69.py'))
 write(R/'KILL_RESUME1082.json',test)
 subprocess.run([PY,'-B','scripts/jq1082_verify.py','longjob',str(base)],check=True)
 stats=read(R/'RECOUNT_LONGJOB1082.json')['machines'];priced=[]
 for id in IDS:
  s=stats[id];assert s['eye_seeds']==2**22;rate=s['eye_seconds']/s['eye_seeds'];remaining=2**32-s['eye_seeds'];hours=(remaining*rate)/7200
  priced.append(dict(id=id,measured_eye_seeds=s['eye_seeds'],measured_eye_seconds=s['eye_seconds'],seconds_per_seed=rate,measured_null_seconds=s['null_seconds'],measured_null_seeds=s['null_seeds'],remaining_eye_seeds=remaining,two_worker_remaining_hours=hours))
 total=sum(x['two_worker_remaining_hours']for x in priced);selected=[];running=0.
 for x in priced:
  if running+x['two_worker_remaining_hours']>44:break
  selected.append(x['id']);running+=x['two_worker_remaining_hours']
 assert selected,'FIRST_MACHINE_EXCEEDS44H'
 price=dict(status='MEASURED_EYE_PLANNING_QUOTE',rows=priced,total_all_three_two_worker_hours=total,selected_machines=selected,selected_two_worker_hours=running,remaining_machines=IDS[len(selected):],cap_hours=44,completed_nulls_skipped=True,completed_test_eye_prefixes_skipped=True,limitations='One worker on the shared Mac; ideal2-way throughput scaling. A small contiguous real seed prefix prices each machine, not a random sample, confidence interval or native-cap worst-case guarantee. No probability-of-solution claim.')
 write(R/'PRICE1082.json',price)
 dest=ROOT/'results/m69_queue_1082/generated';assert not dest.exists();dest.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(base,dest)
 # Keep full test evidence; future production extends the same immutable chunks.
 seed_files=[pin(p)for p in sorted(dest.rglob('*'))if p.is_file()and p.name not in ['PROGRESS.json','RESULT.json','STOP','PAUSED_FOR_KILL.json']and not p.name.endswith('.log')]
 core=[ROOT/'scripts/jq1082_m69.py',ROOT/'scripts/jq1082_common.py',OLD/'FREEZE989.json',OLD/'GATE_RESULTS989.json',OLD/'REQUEST_DRAFT_989.json',R/'KILL_RESUME1082.json',R/'PRICE1082.json']
 hashes={str(p.relative_to(ROOT)):sha(p)for p in core}
 fr=read(OLD/'FREEZE989.json');hashes.update(fr['code_hashes']);hashes.update({str((OLD/'generated'/n).relative_to(ROOT)):h for n,h in fr['binaries'].items()});hashes.update({x['path']:x['sha256']for x in read(OLD/'REQUEST_DRAFT_989.json')['required_ignored_inputs']});hashes.update({x['path']:x['sha256']for x in seed_files})
 req=dict(name='m69_queue_1082',step=1082,command=[PY,'-B','scripts/jq1082_m69.py','--ids',*selected],workers=2,max_hours=44,purpose='Exhaust frozen source-free M69 puzzle seed machines in 03/10/04 order; four certified sealed null windows precede each machine; skip retained test coverage and stop on any key.',status='READY_UNSUBMITTED',unsubmitted=True,selected_machines=selected,remaining_machines=IDS[len(selected):],remaining_coverage={id:[[2**22,2**31],[2**31,2**32]]for id in selected},null_windows='All twelve fresh prescribed windows run and sealed in the retained native test before their corresponding Eye prefix; resumes authenticate and skip that completed work.',measured_price=pin(R/'PRICE1082.json'),kill_resume=pin(R/'KILL_RESUME1082.json'),hashes=hashes,required_ignored_inputs=read(OLD/'REQUEST_DRAFT_989.json')['required_ignored_inputs']+seed_files,preserved_original_commands=read(R/'FROZEN_COMMANDS1082.json'),guard='Submit only under Stage 4 conditions after terminal 1009 collection; no scheduler REQUEST written.')
 write(R/'REQUEST_DRAFT_1082_READY.json',req)
 clock('stage3_checkpoint',selected=selected,two_worker_hours=running,all_three_hours=total,kill_resume='PASS');status('stage3_checkpoint')
if __name__=='__main__':main()
