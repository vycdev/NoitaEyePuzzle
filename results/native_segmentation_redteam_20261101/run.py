"""Task-local serial launcher; all created children are waited before return."""
import os,sys,json,time,signal,resource,subprocess,select,math,faulthandler
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PY='/Users/vycdev/eyeloop/venv/bin/python'
signal.alarm(0)
faulthandler.enable()

def cpu():
    a=resource.getrusage(resource.RUSAGE_SELF); b=resource.getrusage(resource.RUSAGE_CHILDREN)
    return a.ru_utime+a.ru_stime+b.ru_utime+b.ru_stime

def main():
    stage=sys.argv[1]
    log=ROOT/'RUNTIME.json'
    rows=json.loads(log.read_text()) if log.exists() else []
    spent=sum(r['inclusive_cpu_seconds'] for r in rows)
    assert spent<590
    env=os.environ.copy()
    for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): env[key]='1'
    for key in ('TMPDIR','TEMP','TMP'): env[key]=str(ROOT/'generated/tmp')
    env['XDG_CACHE_HOME']=str(ROOT/'generated/cache')
    env['PYTHONPYCACHEPREFIX']=str(ROOT/'generated/cache')
    marker=ROOT/'generated'/f'{stage}.entry'
    script=ROOT/('comparison.py' if stage=='comparison' else 'work.py')
    bootstrap="import signal,resource,runpy,sys,faulthandler; signal.alarm(0); faulthandler.enable(); resource.setrlimit(resource.RLIMIT_CPU,(%d,%d)); sys.path.insert(0,%r); open(%r,'w').write('ENTRY'); sys.argv=[%r,%r]; runpy.run_path(%r,run_name='__main__')" % (max(1,math.floor(585-spent)),max(2,math.floor(586-spent)),str(ROOT),str(marker),str(script),stage,str(script))
    start=time.monotonic(); before=cpu()
    p=subprocess.Popen([PY,'-I','-S','-B','-c',bootstrap],cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    forwarded=[]
    def forward(sig,frame):
        if p.poll() is None: p.send_signal(sig); forwarded.append(sig)
    old={s:signal.signal(s,forward) for s in (signal.SIGINT,signal.SIGTERM)}
    try:
        if stage=='lifecycle':
            assert select.select([p.stdout],[],[],30)[0], 'own child readiness timeout'
            assert p.stdout.readline().strip()=='READY'
            os.kill(os.getpid(),signal.SIGTERM)
        try: out,err=p.communicate(timeout=90)
        except subprocess.TimeoutExpired:
            if not marker.exists():
                p.terminate(); out,err=p.communicate(timeout=10)
            else: out,err=p.communicate(timeout=9000)
    except BaseException:
        if p.poll() is None: p.terminate()
        try: out,err=p.communicate(timeout=10)
        except subprocess.TimeoutExpired: p.kill(); out,err=p.communicate()
        raise
    finally:
        for s,h in old.items(): signal.signal(s,h)
        if p.poll() is None: p.kill(); p.communicate()
        elapsed=cpu()-before
        rows.append(dict(stage=stage,wall_seconds=time.monotonic()-start,inclusive_cpu_seconds=elapsed,
                         returncode=p.returncode,collected=p.returncode is not None,forwarded=forwarded,
                         entry=marker.exists(),startup_stall=(not marker.exists() and elapsed<1 and time.monotonic()-start>=90)))
        log.write_text(json.dumps(rows,indent=2)+'\n')
    print(out,end=''); print(err,end='',file=sys.stderr)
    assert sum(r['inclusive_cpu_seconds'] for r in rows)<=600
    raise SystemExit(p.returncode)

if __name__=='__main__': main()
