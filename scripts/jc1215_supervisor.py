"""One owned direct numerical child; one-thread and6GiB monitored cap."""
from jc1215_common import *
import ctypes, errno, signal
LIB=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True)
LIB.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];LIB.proc_pidinfo.restype=ctypes.c_int
def sample(pid):
    b=ctypes.create_string_buffer(96);ctypes.set_errno(0);n=LIB.proc_pidinfo(pid,4,0,b,96)
    return (int((ctypes.c_uint64*2).from_buffer(b)[1]),int(ctypes.c_int.from_buffer(b,84).value)) if n==96 else (None,ctypes.get_errno())
def run(command,cap,tag):
    c=clock('before_child_'+tag);assert c['remaining_seconds']>cap+RESERVE;assert disk('before_child_'+tag);watch();publication()
    begin=time.monotonic();peak=threads=faults=0;reason=None;status=None;last=begin
    with (G/f'logs/{tag}.log').open('w') as f:
        child=subprocess.Popen(command,stdout=f,stderr=subprocess.STDOUT,cwd=ROOT)
        try:
            while True:
                pid,status0,usage=os.wait4(child.pid,os.WNOHANG)
                if pid:status=status0;break
                rss,nt=sample(child.pid)
                if rss is not None:
                    faults=0;peak=max(peak,rss);threads=max(threads,nt)
                    if rss>6*1024**3:reason='MEMORY';break
                    if nt>1 and 'clang++' not in command[0]:reason='THREAD_CAP';break
                elif nt!=errno.ESRCH:
                    faults+=1
                    if faults>=3:reason='MONITOR_FAULT';break
                if time.monotonic()-begin>cap:reason='TIME';break
                if time.monotonic()-last>=30:
                    watch();publication();last=time.monotonic()
                time.sleep(.25)
        finally:
            if status is None:
                try:os.kill(child.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                _,status,usage=os.wait4(child.pid,0)
            child.returncode=os.waitstatus_to_exitcode(status)
    reason=reason or ('EXIT' if child.returncode==0 else 'CHILD_ERROR')
    x=dict(utc=utc(),tag=tag,command=command,reason=reason,returncode=child.returncode,seconds=time.monotonic()-begin,cap_seconds=cap,peak_rss_bytes=max(peak,int(usage.ru_maxrss)),peak_threads=threads,reaped=True)
    dump('RESOURCE_'+tag,x);return x
