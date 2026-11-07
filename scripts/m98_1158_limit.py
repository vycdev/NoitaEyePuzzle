"""Explicit6GiB per-child address/data limit and real-time alarm on macOS."""
import os, resource, runpy, signal, sys
cap=float(sys.argv[1]);script=sys.argv[2];args=sys.argv[3:]
limit=6*1024**3
for kind in (resource.RLIMIT_AS,resource.RLIMIT_DATA):
    old=resource.getrlimit(kind);hard=old[1]
    resource.setrlimit(kind,(min(limit,hard) if hard!=resource.RLIM_INFINITY else limit,hard))
signal.signal(signal.SIGALRM,lambda *_:os._exit(124))
signal.setitimer(signal.ITIMER_REAL,cap)
sys.argv=[script,*args]
runpy.run_path(script,run_name='__main__')
