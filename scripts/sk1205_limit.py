"""Own-child libproc supervisor, wait4 receipt, and self-reporting fallback.

Only the direct child PID is sampled. No external process tools or rlimits.
"""
import argparse, errno, ctypes, json, os, runpy, signal, subprocess, sys, time
from pathlib import Path
def selfrun(cap,memory,report,script,args):
    import resource
    start=time.monotonic();peak=0
    def sample(*_):
        nonlocal peak
        # Darwin getrusage uses bytes; Linux uses KiB (for portable tests).
        rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)
        peak=max(peak,rss);reason='MEMORY' if peak>memory else 'TIME' if time.monotonic()-start>cap else None
        Path(report).write_text(json.dumps(dict(peak_rss_bytes=peak,reason=reason,seconds=time.monotonic()-start)))
        if reason:os._exit(125 if reason=='MEMORY' else 124)
    signal.signal(signal.SIGALRM,sample);signal.setitimer(signal.ITIMER_REAL,.25,.25)
    sys.argv=[script,*args];sys.path.insert(0,str(Path(script).parent))
    try:runpy.run_path(script,run_name='__main__')
    finally:sample();signal.setitimer(signal.ITIMER_REAL,0)
def stop_owned(pid):
    # Popen.kill calls poll, which can reap the child before our wait4.
    # Signal the owned PID directly; wait4 remains the only reaper.
    try: os.kill(pid,signal.SIGKILL)
    except ProcessLookupError: pass

def main():
    if len(sys.argv)>1 and sys.argv[1]=='--self-child':
        selfrun(float(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5],sys.argv[6:]);return
    p=argparse.ArgumentParser();p.add_argument('--cap',type=float,required=True);p.add_argument('--memory',type=int,required=True);p.add_argument('--mode',choices=['libproc','self'],required=True);p.add_argument('--native',action='store_true');p.add_argument('--race-esrch',action='store_true');p.add_argument('--receipt',required=True);p.add_argument('command',nargs=argparse.REMAINDER);a=p.parse_args()
    queue_wait=0.0
    cmd=a.command[1:] if a.command[0]=='--' else a.command
    selfreport=a.receipt+'.self.json';Path(selfreport).unlink(missing_ok=True)
    command=(cmd if a.native else [sys.executable,*cmd]) if a.mode=='libproc' else [sys.executable,__file__,'--self-child',str(a.cap),str(a.memory),selfreport,*cmd]
    lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True) if a.mode=='libproc' else None
    if lib:lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int
    buf=ctypes.create_string_buffer(96);tick=time.monotonic();child=subprocess.Popen(command);peak=0;faults=0;reason=None;status=None;usage=None;max_faults=0;last_errno=0;samples=0
    try:
        while True:
            pid,status0,ru=os.wait4(child.pid,os.WNOHANG)
            if pid:status=status0;usage=ru;break
            if lib:
                ctypes.set_errno(0)
                got=lib.proc_pidinfo(child.pid,4,0,buf,96)
                sample_errno=ctypes.get_errno()
                if a.race_esrch:
                    time.sleep(.1);got=0;sample_errno=errno.ESRCH
                if got==96:
                    faults=0;samples+=1;rss=(ctypes.c_uint64*2).from_buffer(buf)[1];peak=max(peak,rss)
                    if rss>a.memory:reason='MEMORY'
                else:
                    pid,status0,ru=os.wait4(child.pid,os.WNOHANG)
                    if pid:status=status0;usage=ru;break
                    if sample_errno==errno.ESRCH:
                        _,status,usage=os.wait4(child.pid,0);break
                    faults+=1;max_faults=max(max_faults,faults);last_errno=sample_errno
                    if faults>=3:reason='MONITOR_FAULT'
            if time.monotonic()-tick>a.cap:reason=reason or 'TIME'
            if reason:
                stop_owned(child.pid);_,status,usage=os.wait4(child.pid,0);break
            time.sleep(.25)
    finally:
        if status is None:
            stop_owned(child.pid);_,status,usage=os.wait4(child.pid,0)
        child.returncode=os.waitstatus_to_exitcode(status)
    selfdata=json.loads(Path(selfreport).read_text()) if Path(selfreport).exists() else None
    if selfdata:peak=max(peak,selfdata['peak_rss_bytes']);reason=reason or selfdata['reason']
    waitrss=int(usage.ru_maxrss)*(1 if sys.platform=='darwin' else 1024);peak=max(peak,waitrss)
    if peak>a.memory and reason!='MONITOR_FAULT':reason='MEMORY'
    receipt=dict(injected_ESRCH_preflight=a.race_esrch,queue_wait_seconds=queue_wait,reason=reason or ('EXIT' if child.returncode==0 else 'CHILD_ERROR'),returncode=child.returncode,seconds=time.monotonic()-tick,cap_seconds=a.cap,memory_cap_bytes=a.memory,peak_rss_bytes=peak,wait4_ru_maxrss=usage.ru_maxrss,wait4_rss_bytes=waitrss,reaped=True,successful_libproc_samples=samples,max_consecutive_faults=max_faults,last_errno=last_errno,self_report=selfdata,command=command)
    Path(a.receipt).write_text(json.dumps(receipt,indent=2)+'\n');print('OWN_CHILD_LIMIT',json.dumps(receipt),flush=True)
    sys.exit(0 if receipt['reason']=='EXIT' else 124)
if __name__=='__main__':main()
