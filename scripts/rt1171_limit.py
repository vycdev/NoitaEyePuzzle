"""Own-child Darwin RSS/time supervisor. No process inventory commands.

wait4 is the sole reaper, preserving exit rusage. Three consecutive short
libproc reads while alive constitute a monitor fault. A signal-driven child
heartbeat supplies the authorized self-report fallback without another thread.
"""
import ctypes
import json
import os
import resource
import runpy
import signal
import subprocess
import sys
import time


def wrapped(fd, script, args):
    os.environ['TC2_1165_REPORT_FD']=str(fd)
    def report(*_):
        try:
            os.write(fd, (str(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)+'\n').encode())
        except OSError:
            pass
    heartbeat=os.environ.get('TC2_1165_CHILD_SELF_REPORT')=='1'
    if heartbeat:
        signal.signal(signal.SIGALRM, report)
        signal.setitimer(signal.ITIMER_REAL, .05, 2)
    sys.argv=[script,*args]
    try:
        runpy.run_path(script, run_name='__main__')
    finally:
        if heartbeat:
            signal.setitimer(signal.ITIMER_REAL,0)
            signal.signal(signal.SIGALRM,signal.SIG_IGN)
            report()


def supervise(cap, script, args, limit, monitor):
    start=time.monotonic(); peak=0; failures=0; short_reads=0; samples=0
    reason=None; lib=None; buf=ctypes.create_string_buffer(96)
    if monitor=='libproc':
        try:
            lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True)
            lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int]
            lib.proc_pidinfo.restype=ctypes.c_int
        except OSError:
            monitor='self_report'
    rd,wr=os.pipe(); os.set_blocking(rd,False)
    env=dict(os.environ,TC2_1165_CHILD_SELF_REPORT='1' if monitor=='self_report' else '0')
    p=subprocess.Popen([sys.executable,__file__,'--wrapped',str(wr),script,*args],pass_fds=(wr,),env=env)
    os.close(wr); pending=b''; self_peak=0; self_samples=0; usage=None
    try:
        while True:
            pid,status,usage0=os.wait4(p.pid,os.WNOHANG)
            if pid:
                usage=usage0; p.returncode=os.waitstatus_to_exitcode(status); break
            if monitor=='libproc':
                got=lib.proc_pidinfo(p.pid,4,0,buf,96)
                if got==96:
                    failures=0; samples+=1
                    peak=max(peak,(ctypes.c_uint64*2).from_buffer(buf)[1])
                else:
                    failures+=1; short_reads+=1
                    if failures>=3:
                        pid,status,usage0=os.wait4(p.pid,os.WNOHANG)
                        if pid:
                            usage=usage0; p.returncode=os.waitstatus_to_exitcode(status); break
                        reason='MONITOR_FAULT'
            try:
                pending+=os.read(rd,65536)
                while b'\n' in pending:
                    line,pending=pending.split(b'\n',1)
                    if line:
                        self_peak=max(self_peak,int(float(line))); self_samples+=1
            except BlockingIOError:
                pass
            if monitor=='self_report':
                peak=max(peak,self_peak); samples=self_samples
            if peak>limit: reason='MEMORY'
            if time.monotonic()-start>=cap and reason is None: reason='TIME'
            if reason:
                try:os.kill(p.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                _,status,usage=os.wait4(p.pid,0)
                p.returncode=os.waitstatus_to_exitcode(status); break
            time.sleep(.25)
    finally:
        if p.returncode is None:
            try:os.kill(p.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            _,status,usage=os.wait4(p.pid,0)
            p.returncode=os.waitstatus_to_exitcode(status)
        os.close(rd)
    exit_peak=int(usage.ru_maxrss) if usage else None
    # On Darwin ru_maxrss is bytes, like pti_resident_size.
    return dict(monitor=monitor,reason=reason,returncode=p.returncode,
                peak_rss_bytes=peak,wait4_ru_maxrss_bytes=exit_peak,
                self_report_peak_bytes=self_peak,samples=samples,
                short_reads=short_reads,wall_seconds=time.monotonic()-start,
                memory_cap_bytes=limit,cap_seconds=cap,reaped=True)


if __name__=='__main__':
    if sys.argv[1]=='--wrapped':
        wrapped(int(sys.argv[2]),sys.argv[3],sys.argv[4:])
    else:
        cap=float(sys.argv[1]); receipt=sys.argv[2]; script=sys.argv[3]
        r=supervise(cap,script,sys.argv[4:],int(os.environ.get('TC2_1165_MEMORY',6*1024**3)),os.environ.get('TC2_1165_MONITOR','libproc'))
        with open(receipt,'w') as f: json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
        print('OWN_CHILD_LIMIT',json.dumps(r,sort_keys=True),flush=True)
        sys.exit(125 if r['reason']=='MONITOR_FAULT' else 124 if r['reason'] else r['returncode'])
