"""Only manages its own single child; no process discovery or global signals."""
import os,sys,signal,faulthandler
print('ENTRY runner814',flush=True); signal.alarm(0); faulthandler.enable()
import time,json,subprocess,resource,select,datetime
from pathlib import Path
D=Path(__file__).resolve().parent; ROOT=D.parents[1]
for k in ('TMPDIR','TMP','TEMP'): os.environ[k]=str(D/'generated/tmp')
os.environ['XDG_CACHE_HOME']=str(D/'generated/cache')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
(D/'generated/tmp').mkdir(parents=True,exist_ok=True); (D/'generated/cache').mkdir(exist_ok=True)
stage=sys.argv[1]; path=D/'RUNTIME.json'; rows=json.loads(path.read_text()) if path.exists() else []
assert sum(r['charged_cpu_seconds'] for r in rows)+20<600
assert datetime.datetime.now(datetime.timezone.utc)<datetime.datetime.fromisoformat('2026-11-01T12:08:03+00:00')
cmd=['/Users/vycdev/eyeloop/venv/bin/python','-I','-S','-B','-c',
     'import runpy; runpy.run_path("results/key_selected_return_20261031/boot754.py",run_name="__main__")',str(D/'work.py'),stage]
start=time.monotonic(); p=subprocess.Popen(cmd,cwd=ROOT,env=os.environ.copy(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
forwarded=[]; chunks=[]; err=''; failure=None; stall=False
def forward(sig,frame):
    if p.poll() is None: p.send_signal(sig); forwarded.append(sig)
old={s:signal.signal(s,forward) for s in (signal.SIGTERM,signal.SIGINT)}
try:
    if stage=='lifecycle':
        for expected in ('ENTRY work814 lifecycle','READY'):
            assert select.select([p.stdout],[],[],30)[0], 'own child readiness timeout'
            line=p.stdout.readline(); chunks.append(line); assert line.strip()==expected
        os.kill(os.getpid(),signal.SIGTERM)
    for attempt in range(6):
        try:
            out,err=p.communicate(timeout=30); chunks.append(out); break
        except subprocess.TimeoutExpired:
            print('CHECKPOINT own child running; stage='+stage,flush=True)
            if time.monotonic()-start>=90 and not (D/'generated'/('entry_'+stage)).exists():
                stall=True; raise RuntimeError('startup marker missing after90wall')
    else: raise TimeoutError('own stage180wall cap')
except BaseException as exc:
    failure=repr(exc)
    if p.poll() is None: p.terminate()
    try: out,err=p.communicate(timeout=10)
    except subprocess.TimeoutExpired: p.kill(); out,err=p.communicate()
    chunks.append(out)
finally:
    if p.poll() is None: p.kill(); p.communicate()
    for s,h in old.items(): signal.signal(s,h)
    a=resource.getrusage(resource.RUSAGE_SELF); b=resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu=a.ru_utime+a.ru_stime+b.ru_utime+b.ru_stime
    rows.append(dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),wall_seconds=time.monotonic()-start,
       inclusive_cpu_seconds_at_collection=cpu,charged_cpu_seconds=cpu+3,collected=p.returncode is not None,
       returncode=p.returncode,forwarded=forwarded,failure=failure,startup_stall=bool(stall and cpu<1),relaunches=0,
       accounting='fresh supervisor cumulative SELF+collected CHILDREN, macOS seconds; +3 end-write margin; +20 auxiliary reserve globally',
       descendants=0,descendant_basis='worker source has no subprocess/thread creation; only this supervisor creates one child'))
    path.write_text(json.dumps(rows,sort_keys=True,indent=2)+'\n')
    with (D/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(dict(stage=stage,utc=rows[-1]['utc'],collected=True,cpu_total_charged=sum(x['charged_cpu_seconds'] for x in rows)+20))+'\n')
print(''.join(chunks),end=''); print(err,end='',file=sys.stderr)
assert sum(r['charged_cpu_seconds'] for r in rows)+20<=600
if failure: raise RuntimeError(failure)
raise SystemExit(p.returncode)
