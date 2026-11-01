import os,sys,signal,faulthandler
print('ENTRY runner',flush=True); signal.alarm(0); faulthandler.enable()
import json,time,resource,subprocess,select,math
from pathlib import Path
D=Path(__file__).resolve().parent
for k in ('TMPDIR','TMP','TEMP'): os.environ[k]=str(D/'generated/tmp')
os.environ['XDG_CACHE_HOME']=str(D/'generated/cache')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
stage=sys.argv[1]; log=D/'RUNTIME.json'
rows=json.loads(log.read_text()) if log.exists() else []
spent=sum(r['charged_cpu_seconds'] for r in rows)
assert spent<580
start=time.monotonic(); marker=D/'generated'/f'{stage}.entry'
cmd=['/Users/vycdev/eyeloop/venv/bin/python','-I','-S','-B','-c',
     'import runpy; runpy.run_path("results/key_selected_return_20261031/boot754.py",run_name="__main__")',str(D/'work.py'),stage]
p=subprocess.Popen(cmd,cwd=D.parents[1],env=os.environ.copy(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
forwarded=[]
def forward(sig,frame):
    if p.poll() is None: p.send_signal(sig); forwarded.append(sig)
old={s:signal.signal(s,forward) for s in (signal.SIGTERM,signal.SIGINT)}
out=err=''
try:
    if stage=='lifecycle':
        assert select.select([p.stdout],[],[],30)[0], 'own readiness timeout'
        assert p.stdout.readline().strip()=='ENTRY work lifecycle'
        assert select.select([p.stdout],[],[],30)[0], 'own readiness timeout'
        assert p.stdout.readline().strip()=='READY'
        os.kill(os.getpid(),signal.SIGTERM)
    try: out,err=p.communicate(timeout=60)
    except subprocess.TimeoutExpired:
        print('CHECKPOINT own child still running',flush=True)
        out,err=p.communicate(timeout=30)
except BaseException:
    if p.poll() is None: p.terminate()
    try: out,err=p.communicate(timeout=10)
    except subprocess.TimeoutExpired: p.kill(); out,err=p.communicate()
    raise
finally:
    for s,h in old.items(): signal.signal(s,h)
    if p.poll() is None: p.kill(); p.communicate()
    own=resource.getrusage(resource.RUSAGE_SELF); child=resource.getrusage(resource.RUSAGE_CHILDREN)
    measured=own.ru_utime+own.ru_stime+child.ru_utime+child.ru_stime
    wall=time.monotonic()-start
    rows.append(dict(stage=stage,wall_seconds=wall,inclusive_cpu_seconds_at_collection=measured,
        charged_cpu_seconds=max(measured+2,2*wall+2),measurement='fresh supervisor cumulative SELF+CHILDREN in macOS seconds; includes bootstrap; charge adds end-write margin and2wall bound',
        collected=p.returncode is not None,returncode=p.returncode,forwarded=forwarded,entry=marker.exists(),startup_stall=not marker.exists() and wall>=90 and measured<1,relaunches=0))
    log.write_text(json.dumps(rows,indent=2)+'\n')
print(out,end=''); print(err,end='',file=sys.stderr)
assert sum(r['charged_cpu_seconds'] for r in rows)<=600
raise SystemExit(p.returncode)
