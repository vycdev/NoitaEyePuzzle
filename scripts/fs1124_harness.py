"""One owned solver child at a time; persisted receipt precedes assertions."""
from fs1124_common import *
def run_child(action,label,cap=60,**params):
 request=G/f'inputs/{label}.request.json';output=G/f'outputs/{label}.result.json';log=G/f'outputs/{label}.log'
 write(request,dict(action=action,label=label,cap=cap,params=params))
 start=time.monotonic()
 with log.open('w') as f:
  child=subprocess.Popen([sys.executable,str(ROOT/'scripts/fs1124_worker.py'),str(request),str(output)],stdout=f,stderr=subprocess.STDOUT,cwd=ROOT,start_new_session=True)
  try:child.wait(timeout=cap+10);killed=False
  except subprocess.TimeoutExpired:
   import signal
   os.killpg(child.pid,signal.SIGKILL);child.wait();killed=True
 elapsed=time.monotonic()-start
 if output.exists():obj=read(output)
 else:obj=dict(status='CAPPED' if killed else 'ERROR',reason='hard outer watchdog' if killed else 'child exited without result',keys=[],seconds=elapsed)
 obj.update(outer_seconds=elapsed,outer_cap=cap+10,requested_cap=cap,child_returncode=child.returncode,hard_killed=killed,request=pin(request),log=pin(log))
 if elapsed>cap and action not in ['legacy_z3']:obj.update(status='CAPPED',reason='build + imports + search exceeded cap')
 progress=G/f'outputs/{label}.progress.json'
 if progress.exists():obj['last_progress']=read(progress)
 kp=G/f'outputs/{label}.keys.jsonl'
 if kp.exists() and 'all_keys' not in obj:
  obj['all_keys']=pin(kp);records=0
  for line in kp.read_text().splitlines():
   try:json.loads(line);records+=1
   except ValueError:break
  obj.setdefault('accepted_keys',records)
 write(output,obj)
 with (R/'CALLS1124.jsonl').open('a') as f:f.write(json.dumps(dict(label=label,action=action,result=pin(output),status=obj['status'],seconds=elapsed,hard_killed=killed))+'\n')
 return obj
