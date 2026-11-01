print('787_WORKER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,runpy,time,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common787 import *
w=int(sys.argv[1]);done=set()
while True:
 heartbeat()
 if(G/'STOP').exists():break
 pp=[p for p in sorted((G/'jobs').glob(f'*_{w}.json'))if p.name not in done]
 if not pp:time.sleep(1);continue
 p=pp[0];done.add(p.name);job=read(p);t=time.monotonic();c=time.process_time()
 write(G/f'worker{w}.state.json',dict(state='running',job=p.name,utc=utc(),own_cpu=c))
 try:
  sys.argv=[str(D/job['script']),*map(str,job.get('args',[]))];runpy.run_path(sys.argv[0],run_name='__main__');out=dict(ok=True)
 except BaseException as e:
  traceback.print_exc();out=dict(ok=False,error=repr(e),trace=traceback.format_exc())
 write(G/'jobs'/(p.stem+'.done.json'),dict(**out,utc=utc(),wall_s=time.monotonic()-t,cpu_s=time.process_time()-c))
 write(G/f'worker{w}.state.json',dict(state='idle',utc=utc(),own_cpu=time.process_time()))
print('787_WORKER_FINISHED',w,flush=True)
