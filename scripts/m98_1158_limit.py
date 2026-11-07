"""Explicit6GiB own-child RSS watchdog and real-time cap on macOS.

Darwin in this sandbox rejects RLIMIT_AS/DATA, and its Python virtual mapping
already exceeds6GiB. The supervisor reads only its own child's task RSS and
kills/reaps that child at6GiB, with0.25second sampling. It spawns no helpers.
"""
import ctypes, os, signal, subprocess, sys, time
cap=float(sys.argv[1]);script=sys.argv[2];args=sys.argv[3:];limit=6*1024**3
lib=ctypes.CDLL('/usr/lib/libproc.dylib');buf=ctypes.create_string_buffer(96)
start=time.monotonic();p=subprocess.Popen([sys.executable,script,*args]);why=None;peak=0
try:
    while p.poll() is None:
        got=lib.proc_pidinfo(p.pid,4,0,buf,96)
        if got==96:
            rss=(ctypes.c_uint64*2).from_buffer(buf)[1];peak=max(peak,rss)
            if rss>limit:why='MEMORY6GIB';break
        elif p.poll() is None:
            why='MEMORY_MONITOR_UNAVAILABLE';break
        if time.monotonic()-start>cap:why='TIME';break
        time.sleep(.25)
    if why:p.kill()
    code=p.wait()
finally:
    if p.poll() is None:p.kill();p.wait()
print('OWN_CHILD_LIMIT',dict(cap_seconds=cap,memory_cap_bytes=limit,peak_rss_bytes=peak,reason=why,reaped=True),flush=True)
sys.exit(124 if why else code)
