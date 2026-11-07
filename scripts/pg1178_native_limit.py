"""libproc supervisor of one owned native puzzle child; no process enumeration."""
import argparse,ctypes,json,os,subprocess,time
from pathlib import Path
def main():
    p=argparse.ArgumentParser();p.add_argument('--cap',type=float,required=True);p.add_argument('--memory',type=int,required=True);p.add_argument('--mode',choices=['libproc'],required=True);p.add_argument('--receipt',required=True);p.add_argument('command',nargs=argparse.REMAINDER);a=p.parse_args()
    cmd=a.command[1:] if a.command[0]=='--' else a.command
    lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True)
    lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int
    buf=ctypes.create_string_buffer(96);tick=time.monotonic();child=subprocess.Popen(cmd);peak=0;faults=0;samples=0;reason='EXIT';status=None
    try:
        while True:
            pid,st,ru=os.wait4(child.pid,os.WNOHANG)
            if pid:status=st;break
            got=lib.proc_pidinfo(child.pid,4,0,buf,96)
            if got==96:
                faults=0;samples+=1;peak=max(peak,(ctypes.c_uint64*2).from_buffer(buf)[1])
            else:faults+=1
            if peak>a.memory or faults>=3 or time.monotonic()-tick>a.cap:
                reason='MEMORY' if peak>a.memory else 'MONITOR_FAULT' if faults>=3 else 'TIME'
                child.kill();_,status,ru=os.wait4(child.pid,0);break
            time.sleep(.25)
    finally:
        if status is None:child.kill();_,status,ru=os.wait4(child.pid,0)
        child.returncode=os.waitstatus_to_exitcode(status)
    peak=max(peak,int(ru.ru_maxrss))
    if reason=='EXIT' and child.returncode:reason='CHILD_ERROR'
    x=dict(reason=reason,returncode=child.returncode,seconds=time.monotonic()-tick,cap_seconds=a.cap,memory_cap_bytes=a.memory,peak_rss_bytes=peak,reaped=True,successful_libproc_samples=samples,command=cmd)
    Path(a.receipt).write_text(json.dumps(x,indent=2)+'\n')
    raise SystemExit(0 if reason=='EXIT' else 124)
if __name__=='__main__':main()
