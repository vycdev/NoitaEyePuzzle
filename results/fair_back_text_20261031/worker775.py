print('775_WORKER_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,time,traceback
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base775 import *
slot=int(sys.argv[1]);done=set()
while True:
 p=G/f'JOB{slot}.json'
 if not p.exists():time.sleep(1);continue
 try:job=read(p)
 except (ValueError,OSError):time.sleep(1);continue
 jid=job['job']
 if jid in done:time.sleep(1);continue
 if job['function']=='stop':break
 clock('worker_job_before',slot=slot,job=jid)
 try:
  import importlib
  module=importlib.import_module(job['module']);module=importlib.reload(module);out=getattr(module,job['function'])(**job.get('args',{}))
  save(f'{jid}.DONE.json',dict(status='DONE',result=out),G)
 except BaseException as e:
  traceback.print_exc();save(f'{jid}.DONE.json',dict(status='ERROR',error=repr(e)),G)
 done.add(jid);clock('worker_job_after',slot=slot,job=jid)
