print('784_WORKER_ENTRY', flush=True)
import faulthandler; faulthandler.enable()
import sys, runpy, time, traceback, os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common784 import *
w=int(sys.argv[1]);done=set()
write(G/f'worker{w}.state.json',{'state':'started','utc':utc(),'own_cpu':time.process_time()})
while True:
    write(G/f'worker{w}.cpu.json',{'own_cpu':time.process_time(),'utc':utc()})
    if (G/'STOP').exists(): break
    files=sorted((G/'jobs').glob(f'*_{w}.json'))
    pending=[p for p in files if p.name not in done]
    if not pending: time.sleep(1);continue
    p=pending[0];job=read(p);done.add(p.name)
    write(G/f'worker{w}.state.json',{'state':'running','job':p.name,'utc':utc(),'own_cpu':time.process_time()})
    t=time.monotonic();c=time.process_time()
    try:
        sys.argv=[str(D/job['script']),*map(str,job.get('args',[]))]
        runpy.run_path(sys.argv[0],run_name='__main__')
        write(G/'jobs'/(p.stem+'.done.json'),{'ok':True,'utc':utc(),'wall_s':time.monotonic()-t,'cpu_s':time.process_time()-c})
    except BaseException as e:
        traceback.print_exc()
        write(G/'jobs'/(p.stem+'.done.json'),{'ok':False,'error':repr(e),'trace':traceback.format_exc(),'utc':utc(),'wall_s':time.monotonic()-t,'cpu_s':time.process_time()-c})
    write(G/f'worker{w}.state.json',{'state':'idle','utc':utc(),'own_cpu':time.process_time()})
print('784_WORKER_FINISHED',w,flush=True)
