"""External timeout for the native literal procedure screen."""
import argparse,ctypes,json,subprocess,time,sys
from datetime import datetime,timezone
from pathlib import Path
import developer_passphrases_20261024 as task
p=argparse.ArgumentParser();p.add_argument('--group',default='all');p.add_argument('--seconds',type=int,default=3300);a=p.parse_args();task.guard()
control=task.load('PROCEDURE_CONTROLS.json');assert control['status']=='PASS'
assert control['native_source_sha256']==task.sha((task.ROOT/'scripts/developer_passphrase_procedures_20261024.cpp').read_bytes())
assert control['native_binary_sha256']==task.sha((task.GEN/'procedures.exe').read_bytes())
cap=min(a.seconds,task.DEADLINE-time.time()-60);assert cap>0
cmd=[str(task.GEN/'procedures.exe'),str(task.GEN/f'PROCEDURE_MATERIAL_{a.group}.bin'),str(task.GEN/f'PROCEDURE_TOP_{a.group}.tsv'),str(task.OUT/f'PROCEDURE_NATIVE_{a.group}.json'),str(int(cap-5))]
t=time.time();status='UNKNOWN';code=None
try:
 ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
 with (task.GEN/f'LOG_procedure_{a.group}.txt').open('w',encoding='utf8') as log:
  try:r=subprocess.run(cmd,cwd=task.ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=cap,check=False);code=r.returncode;status='COMPLETE' if code==0 else 'FAILED_OR_CAPPED'
  except subprocess.TimeoutExpired:status='EXTERNAL_TIMEOUT'
finally:
 ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
 task.save(f'RUN_procedure_{a.group}.json',dict(status=status,returncode=code,start_utc=datetime.fromtimestamp(t,timezone.utc).isoformat(),end_utc=task.utc(),wall_seconds=time.time()-t,external_timeout_seconds=cap,command=cmd));print(status,code,time.time()-t,flush=True)
if status!='COMPLETE':sys.exit(1)
