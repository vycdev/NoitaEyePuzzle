print('759_WATCHDOG_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,time,pathlib,subprocess,ctypes as C,json,signal
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'
# proc_pid_rusage reports only this supervisor's direct child; no process inventory.
lib=C.CDLL('/usr/lib/libproc.dylib');lib.proc_pid_rusage.argtypes=[C.c_int,C.c_int,C.c_void_p]
def cpu(pid):
 b=C.create_string_buffer(4096)
 if lib.proc_pid_rusage(pid,0,b):return None
 return (C.c_uint64.from_buffer(b,16).value+C.c_uint64.from_buffer(b,24).value)/1e9
stage=sys.argv[1];retries=0;target='run759.py' if stage in ('inspect','audit') else 'stages759.py'
while True:
 cmd=["/Users/vycdev/eyeloop/venv/bin/python","-I","-S","-B","-c",'print("759_BOOT",flush=True);import faulthandler;faulthandler.enable();import sys,runpy;sys.argv=["results/key_selected_return_20261031/boot754.py",'+repr("results/map_corner_redteam_20261031/"+target)+','+repr(stage)+'];runpy.run_path(sys.argv[0],run_name="__main__")']
 logfile=G/(stage+'_launch'+str(retries)+'.log');f=logfile.open('a');p=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL);started=time.monotonic();checked=False
 print('CHILD',p.pid,stage,flush=True)
 while p.poll() is None:
  elapsed=time.monotonic()-started
  if not checked and elapsed>=90:
   measured=cpu(p.pid);checked=True
   if measured is None:
    with (D/'WATCHDOG.jsonl').open('a') as out:out.write(json.dumps(dict(event='CPU_QUERY_DENIED',stage=stage,pid=p.pid,wall=elapsed))+'\n')
   elif measured<1:
    p.terminate();p.wait();f.close()
    with (D/'WATCHDOG.jsonl').open('a') as out:out.write(json.dumps(dict(event='STARTUP_STALL',stage=stage,pid=p.pid,wall=elapsed,cpu=measured,relaunch=retries<2))+'\n')
    if retries>=2:raise SystemExit('three startup stalls')
    retries+=1;break
  time.sleep(2)
 else:
  f.close();print(logfile.read_text()[-5000:],flush=True);raise SystemExit(p.returncode)
