print('OCCUPANCY_CHECKS_ENTRY',flush=True)
import os,sys,signal,faulthandler
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
R=Path(__file__).resolve().parent; REPO=R.parents[1]
os.environ.update(TMPDIR=str(R/'generated/tmp'),XDG_CACHE_HOME=str(R/'generated/cache'),UV_THREADPOOL_SIZE='1')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[k]='1'
import json,runpy,resource,time,subprocess,contextlib,io
mode=sys.argv[1]; started=time.time(); own0=resource.getrusage(resource.RUSAGE_SELF); child0=resource.getrusage(resource.RUSAGE_CHILDREN)
p=R/'DELIVERY_CHECKS.json'; receipt=json.loads(p.read_text()) if p.exists() else {}
log=io.StringIO(); okay=True; node=None
try:
    script='scripts/build_research_map.py' if mode=='map' else 'scripts/check_artifact_budget.py'
    sys.argv=[str(REPO/script)]
    with contextlib.redirect_stdout(log): runpy.run_path(str(REPO/script),run_name='__main__')
except SystemExit as ex: okay=ex.code in (0,None)
if mode=='map' and okay:
    result=subprocess.run(['node','--single-threaded','--v8-pool-size=1','tests/test_research_map.cjs'],cwd=REPO,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    (R/'generated/map_test.log').write_text(result.stdout); node=dict(exit=result.returncode,collected=True,command=result.args); okay=result.returncode==0
own=resource.getrusage(resource.RUSAGE_SELF); child=resource.getrusage(resource.RUSAGE_CHILDREN)
receipt[mode]=dict(utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),passed=okay,output=log.getvalue(),node=node,own_cpu=own.ru_utime+own.ru_stime-own0.ru_utime-own0.ru_stime,children_cpu=child.ru_utime+child.ru_stime-child0.ru_utime-child0.ru_stime,wall=time.time()-started)
p.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n'); print(json.dumps(receipt[mode]))
if not okay: sys.exit(1)
