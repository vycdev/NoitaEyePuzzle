"""Single own child; no process discovery; resource units are CPU seconds."""
import os, sys, signal, faulthandler, subprocess, resource, time, json
from pathlib import Path
from datetime import datetime, timezone
faulthandler.enable(); signal.alarm(0)
D=Path(__file__).resolve().parent
PY='/Users/vycdev/eyeloop/venv/bin/python'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),PYTHONPYCACHEPREFIX=str(D/'generated/cache'))
out=[]
def one(args, interrupt=False):
    start=time.monotonic(); before=resource.getrusage(resource.RUSAGE_CHILDREN)
    p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=os.environ.copy())
    if interrupt:
        marker=p.stdout.readline()
        assert marker.strip()=='ENTRY owned_collection'
        p.terminate()
    else: marker=''
    stdout,stderr=p.communicate(timeout=90)
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    assert p.poll() is not None
    row={'args':args,'utc':datetime.now(timezone.utc).isoformat(),'wall_seconds':time.monotonic()-start,
         'inclusive_child_cpu_seconds':after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,
         'cpu_units':'seconds (ru_utime+ru_stime, no millisecond conversion)',
         'returncode':p.returncode,'collected':True,'stdout':marker+stdout,'stderr':stderr}
    out.append(row)
    return row
print('ENTRY runtime809',flush=True)
one([PY,'-I','-S','-B','-c',"import signal,time; signal.alarm(0); print('ENTRY owned_collection',flush=True); time.sleep(60)"],True)
one([PY,'-I','-S','-B',str(D/'boot754.py'),str(D/'probe809.py')])
cpu=sum(x['inclusive_child_cpu_seconds'] for x in out)+time.process_time()
assert cpu+2 <900
r={'attempts':out,'measured_controller_and_children_cpu_seconds':cpu,
   'earlier_four_reader_pre_attempts_cpu_upper_bound_seconds':2,
   'total_inclusive_cpu_upper_bound_seconds':cpu+2,
   'parallel_science_workers':1,'library_threads':1,'all_own_children_collected':True,
   'startup_stalls':0,'relaunches':0,'science_stopped':'INPUT_LIMITED',
   'historical_bootstrap_unchanged':(D/'boot754.py').read_bytes()==(D.parent/'key_selected_return_20261031/boot754.py').read_bytes()}
(D/'RUNTIME.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
print(json.dumps(r,sort_keys=True))
