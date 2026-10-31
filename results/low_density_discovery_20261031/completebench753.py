"""Finish timing-truncated validation within the original Stage3 deadline.
This never retries a full120s cap, a killed method, or a bench error.
"""
import subprocess
from run753 import *
from consumers753 import *
def completion():
 now=clock('bench_completion_before');logs=[json.loads(x) for x in (ROOT/'CLOCK.jsonl').read_text().splitlines()];start=next(x for x in logs if x['stage']=='stage3_before');deadline=read('START.json')['monotonic']+start['awake_seconds']+3900
 methods=read('METHODS.json');admit=read('METHOD_ADMISSION.json');events=[]
 remaining=deadline-time.monotonic()
 if remaining>130:
  from hoistproof753 import proof
  proof(min(deadline-125,time.monotonic()+75))
  set_stage_deadline(max(0,deadline-time.monotonic()))
  buildrow=run(749300000,'N13_hoist_completion',min(90,max(1,deadline-time.monotonic()-125)),'build','M3_hoist');save('N13_HOIST_COMPLETION.json',buildrow)
 for m in methods:
  if m['family']=='M1' and any(x['bench']=='PASS' and x['family']=='M1' for x in methods):continue
  if m['bench'] not in ['INCOMPLETE_TIME','INCOMPLETE_CAP']:continue
  name=m['name'];bench=read('BENCH.json')['rows'];prior=read(f'BENCH_{name}.json');prefix=[]
  for r in prior['rows']:
   if r.get('identity') and r.get('complete'):prefix.append(r)
   else:break
  last=prior['rows'][-1] if prior['rows'] else None
  if last and last.get('output') and not last.get('complete') and last.get('cap',120)>=119.9:continue
  remaining=deadline-time.monotonic()
  if remaining<125:break
  # Persistent child eliminates interpreter restarts; every case gets the same
  #120s bound and a fresh solver. No production timing is changed or regraded.
  spec=dict(method=name,rows=bench[len(prefix):],cap=remaining-2);save('generated/bench_batch.spec.json',spec)
  oldsummary=ROOT/'generated/bench_batch.summary.json'
  if oldsummary.exists():save(f'generated/bench_batch.previous_{name}.json',read('generated/bench_batch.summary.json'))
  save('generated/bench_batch.summary.json',[]);save('generated/bench_batch.active.json',dict(started=time.monotonic(),stem='import'))
  for attempt in range(3):
   if deadline-time.monotonic()<123:break
   log=ROOT/f'generated/bench_completion_{name}_{attempt}.log';w=time.monotonic();c0=resource.getrusage(resource.RUSAGE_CHILDREN);stall=False;timed=False
   with log.open('w') as f:
    proc=subprocess.Popen([PYTHON,'-B',str(ROOT/'batchbench753.py'),'generated/bench_batch.spec.json'],stdout=f,stderr=subprocess.STDOUT)
    while proc.poll() is None:
     elapsed=time.monotonic()-w
     if elapsed>=90 and stall_state(elapsed,live_cpu(proc.pid)):stall=True;break
     active=read('generated/bench_batch.active.json')
     if time.monotonic()>=deadline-1 or (active.get('started') is not None and time.monotonic()-active['started']>=120):timed=True;break
     wait_for=min(5,max(.001,deadline-1-time.monotonic()),max(.001,120-(time.monotonic()-active['started'])) if active.get('started') is not None else 5)
     try:proc.wait(timeout=wait_for)
     except subprocess.TimeoutExpired:pass
    if proc.poll() is None:
     proc.terminate()
     try:proc.wait(timeout=1)
     except subprocess.TimeoutExpired:proc.kill();proc.wait()
   c1=resource.getrusage(resource.RUSAGE_CHILDREN);cpu=c1.ru_utime+c1.ru_stime-c0.ru_utime-c0.ru_stime
   if stall:
    text=log.read_text();trace=next((s.strip() for s in reversed(text.splitlines()) if 'File ' in s),'no marker' if 'ENTRY_753' not in text else 'no traceback')
    with (ROOT/'STARTUP_STALLS.jsonl').open('a') as f:f.write(json.dumps(dict(stem='bench_completion_'+name,attempt=attempt,status='STARTUP_STALL',wall=time.monotonic()-w,cpu=cpu,traceback_line=trace,log=str(log.relative_to(ROOT))))+'\n')
    continue
   events.append(dict(method=name,wall=time.monotonic()-w,cpu=cpu,timed=timed,returncode=proc.returncode,log=str(log.relative_to(ROOT))));break
  new=read('generated/bench_batch.summary.json');status='INCOMPLETE_TIME'
  for b,r in zip(bench[len(prefix):],new):
   if not r.get('output'):status='BENCH_ERROR';break
   assert digest(ROOT/r['output'])==r['output_sha256'];out=read(r['output']);expected=read(b['reference']);r['identity']=canonical(out)==expected
   if out.get('bench_witness_unsat'):status='KILLED_LEGAL_KEY_EXCLUDED';break
   if out['complete'] and not r['identity']:status='KILLED_CATALOGUE_MISMATCH';break
   if not out['complete']:status='INCOMPLETE_CAP';break
   prefix.append(r)
  if len(prefix)==len(bench):status='PASS'
  receipt=dict(method=name,status=status,rows=prefix,initial_receipt=f'BENCH_{name}.json',initial_values_unchanged=True,original_stage_deadline=deadline)
  save(f'BENCH_COMPLETION_{name}.json',receipt);m['initial_packets_checked']=m.get('packets_checked');m['packets_checked']=len(prefix);m['bench']=status;m['completion_receipt']=f'BENCH_COMPLETION_{name}.json';admit[name]=status
  save('METHODS.json',methods);save('METHOD_ADMISSION.json',admit)
 save('BENCH_COMPLETION.json',dict(events=events,mode='Same original Stage3 limit; same per-packet120s cap; only timing-truncated cases resume; no killed method revived',checkpoint=clock('bench_completion_checkpoint')))
 s=read('STAGE3.json');s['completion']=True;s['checkpoint']=clock('stage3_completion_checkpoint');save('STAGE3.json',s)
