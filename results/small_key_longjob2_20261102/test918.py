from common918 import *
import signal
checkpoint('stage2_resume_before');t=time.monotonic();out=G/'pilot';pilot=read(out/'RESULT.json');assert pilot['label']=='PILOT_PASS' and pilot['plant_passes']==2 and pilot['null_accepted']==0
write(R/'PILOT_GRADES.json',pilot)
# Pilot is serial by case despite the2-worker ceiling; conservatively charge2*wall.
pilot_progress=read(out/'PROGRESS.json');charge('stage2_pilot',2*pilot_progress['elapsed_session_seconds'],numerical_workers_max=2)
cmd=[sys.executable,str(ROOT/'scripts/small_key_gate_longjob.py'),'--resume'];log=G/'resume-test.log';base=ROOT/'results/small_key_gate/generated'
env=dict(os.environ,LONGJOB_WORKERS='2')
def launch():
 f=log.open('a');p=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT);return p,f
def wait_seconds(p,seconds):
 deadline=time.monotonic()+seconds
 while p.poll() is None and time.monotonic()<deadline:time.sleep(min(5,max(.01,deadline-time.monotonic())))
 assert p.poll() is None,('EARLY_EXIT',p.returncode,log.read_text()[-5000:])
p,f=launch();wait_seconds(p,180)
progress=read(base/'PROGRESS.json');assert progress['completed_chunks']>0
before={str(p.relative_to(base)):(sha(p),p.stat().st_mtime_ns) for p in (base/'chunks').rglob('*.json')}
assert before;p.send_signal(signal.SIGTERM);assert p.wait(timeout=90)==0;f.close()
after_stop={str(p.relative_to(base)):(sha(p),p.stat().st_mtime_ns) for p in (base/'chunks').rglob('*.json')}
assert all(after_stop[k]==v for k,v in before.items());stopped=read(base/'PROGRESS.json');assert stopped['event']=='STOPPED_CHECKPOINT'
p,f=launch();wait_seconds(p,30);p.send_signal(signal.SIGTERM);assert p.wait(timeout=90)==0;f.close()
after_resume={str(p.relative_to(base)):(sha(p),p.stat().st_mtime_ns) for p in (base/'chunks').rglob('*.json')};assert all(after_resume[k]==v for k,v in after_stop.items())
progress=read(base/'PROGRESS.json');sess=progress['session_history'][-1];assert sess['resumed_chunks']==len(after_stop) and sess['new_chunks']>0
receipt=dict(label='RESUME_PASS',seconds_first_run=180,seconds_second_run=30,signal='SIGTERM own coordinator; both own numerical children drain current chunks and exit',finished_before_signal=len(before),finished_at_stop=len(after_stop),finished_after_resume=len(after_resume),prior_chunk_bytes_and_mtimes_unchanged=True,resumed_chunks=sess['resumed_chunks'],new_chunks=sess['new_chunks'],gate_sha256=sha(R/'GATE.md'),progress_sha256=sha(base/'PROGRESS.json'),manifest_sha256=sha(base/'MANIFEST.json'),forecast_two_worker_hours=read(base/'MANIFEST.json')['forecast_two_worker_hours'],seconds=time.monotonic()-t)
write(R/'RESUME_TEST.json',receipt);(R/'resume-test.log').write_text(log.read_text());charge('stage2_resume',2*(time.monotonic()-t),numerical_workers_max=2);checkpoint('stage2_complete',label='PASS',resume=receipt,pilot=pilot['label'])
