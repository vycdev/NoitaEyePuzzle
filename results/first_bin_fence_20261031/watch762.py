print('762_WATCH_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,pathlib,subprocess,time,ctypes as C
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),UV_THREADPOOL_SIZE='1')
lib=C.CDLL('/usr/lib/libproc.dylib');lib.proc_pid_rusage.argtypes=[C.c_int,C.c_int,C.c_void_p]
def child(cmd,tag):
 for attempt in range(3):
  log=G/(tag+'_launch'+str(attempt)+'.log')
  with log.open('a') as f:
   p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT);p.stdin.close();start=time.monotonic();checked=False
   while p.poll() is None:
    if not checked and time.monotonic()-start>=90:
     checked=True;b=C.create_string_buffer(4096);rc=lib.proc_pid_rusage(p.pid,0,b);cpu=None if rc else (C.c_uint64.from_buffer(b,16).value+C.c_uint64.from_buffer(b,24).value)/1e9
     if cpu is not None and cpu<1:
      p.terminate();p.wait()
      with (D/'WATCHDOG.jsonl').open('a') as w:w.write(__import__('json').dumps(dict(event='STARTUP_STALL',tag=tag,attempt=attempt,cpu=cpu,wall=time.monotonic()-start))+'\n')
      break
    time.sleep(2)
   else:
    if p.returncode:raise RuntimeError((tag,p.returncode,log.read_text()[-6000:]))
    return
 raise RuntimeError('three STARTUP_STALL events: '+tag)
if __name__=='__main__':
 stage=sys.argv[1]
 cmd=['/Users/vycdev/eyeloop/venv/bin/python','-I','-S','-B','-c','print("762_BOOT",flush=True);import faulthandler;faulthandler.enable();import sys,runpy;sys.argv=["results/key_selected_return_20261031/boot754.py","results/first_bin_fence_20261031/study762.py",'+repr(stage)+'];runpy.run_path(sys.argv[0],run_name="__main__")']
 child(cmd,stage)
 print((G/(stage+'_launch0.log')).read_text()[-6000:],flush=True)
