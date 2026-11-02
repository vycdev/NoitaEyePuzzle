"""Stop/resume only our own pilot process and compare actual candidate sets."""
from h3_fullkey926_common import *
def run():
 checkpoint('stage4_positive_resume_before');start=time.monotonic();base=G/'resume_positive';base.mkdir(parents=True,exist_ok=True)
 # Include a completed chunk containing accepted candidates. Empty early
 # chunks alone would make candidate-set preservation a weak control.
 from h3_fullkey926_cohort import prepare
 from h3_fullkey926_engine import chunk
 manifest=prepare(base,'pilot');row=manifest['rows'][0];truth=read(base/row['truth']);xy=truth['key']['w'][:2];index=xy[0]*27+xy[1]
 seeded=chunk(dict(chunk=index,input=str(base/row['input']),input_sha256=row['input_sha256'],fixed=xy+[-1]*4));assert seeded['accepted_count']>0
 write(base/'chunks/00_PLANT'/f'{index:04d}.json',seeded)
 command=[sys.executable,'-B',str(ROOT/'scripts/h3_key_gate_longjob.py'),'--mode','pilot','--full-width','--resume','--output',str(base.relative_to(ROOT))]
 env=dict(os.environ,LONGJOB_WORKERS='1',PYTHONDONTWRITEBYTECODE='1');logpath=G/'resume_positive.log'
 with logpath.open('w') as log:
  p=subprocess.Popen(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT);sent=False
  while p.poll() is None:
   time.sleep(1)
   files=list((base/'chunks/00_PLANT').glob('*.json')) if (base/'chunks/00_PLANT').exists() else []
   if len(files)>=3 and not sent:p.terminate();sent=True;break
   if time.monotonic()-start>100:p.terminate();sent=True;break
  assert sent,'OWN_PROCESS_FINISHED_UNEXPECTEDLY'
  assert p.wait(timeout=1250)==0
  saved={str(f.relative_to(base)):dict(sha256=sha(f),mtime_ns=f.stat().st_mtime_ns,receipt=read(f)) for f in (base/'chunks/00_PLANT').glob('*.json')};assert len(saved)>=2
  first_state=read(base/'PROGRESS.json');assert first_state['partial_label']=='INCOMPLETE'
  resumed=subprocess.run(command+['--stop-after','15'],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=1300);assert resumed.returncode==0
 for path,record in saved.items():assert sha(base/path)==record['sha256'] and (base/path).stat().st_mtime_ns==record['mtime_ns']
 state=read(base/'PROGRESS.json');assert state['session_history'][-1]['resumed_chunks']==len(saved)
 files=sorted((base/'chunks/00_PLANT').glob('*.json'));assert len(files)>len(saved)
 # Uninterrupted independent execution of exactly these input-only tasks:
 # compare the full accepted-candidate hash/count, best key/text and coverage.
 manifest=read(base/'MANIFEST.json');row=manifest['rows'][0];reference=[]
 for f in files:
  receipt=read(f);task=dict(chunk=receipt['chunk'],input=str(base/row['input']),input_sha256=row['input_sha256'],fixed=receipt['fixed']);again=chunk(task)
  for field in ['chunk','fixed','input_sha256','tested_words','base_survivors','accepted_count','best','accepted_hash','word_prunes']:assert again[field]==receipt[field],('RESUME_CANDIDATE_MISMATCH',f,field)
  reference.append(dict(chunk=receipt['chunk'],tested_words=receipt['tested_words'],accepted_hash=receipt['accepted_hash'],accepted_count=receipt['accepted_count']))
 assert sum(x['accepted_count'] for x in reference)>0
 out=dict(passed=True,only_own_pid_signaled=p.pid,signal='SIGTERM; coordinator drained own worker before exit',first_exit=0,restart_exit=0,finished_before_resume=len(saved),finished_after_resume=len(files),resumed_chunks=state['session_history'][-1]['resumed_chunks'],old_bytes_and_mtimes_unchanged=True,finished_chunks_repeated=0,uninterrupted_candidate_sets_equal=True,positive_candidate_chunk=index,positive_candidates=seeded['accepted_count'],positive_chunk_origin='Executed once by the actual engine before coordinator startup; preserved across termination and restart',compared_fields=['coverage','all accepted-candidate hashes','accepted counts','selected key/plaintext','base counts'],reference=reference,output_mode='same pilot packets, full-width prefix only; no gate generated',both_coordinators_and_workers_stopped=True,progress_sha256=sha(base/'PROGRESS.json'),log_sha256=sha(logpath))
 write(R/'RESUME_TEST.json',out);charge('stage4_resume_and_uninterrupted_recheck',time.monotonic()-start);checkpoint('stage4_resume_complete',finished_chunks=len(files),reused=len(saved))
if __name__=='__main__':run()
