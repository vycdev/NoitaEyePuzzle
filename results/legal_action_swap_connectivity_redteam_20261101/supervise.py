"""One owned child, blocking collection, no inherited OWN timers."""
import os,sys,subprocess,time,resource,json,signal
from pathlib import Path
D=Path(__file__).resolve().parent
PY='/Users/vycdev/eyeloop/venv/bin/python3.12'
def write(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def main():
    label=sys.argv[1];args=sys.argv[2:];env=dict(os.environ)
    disabled=sorted(k for k in env if k.startswith('OWN'))
    for k in disabled:env.pop(k,None)
    for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:env[k]='1'
    env.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),PYTHONDONTWRITEBYTECODE='1')
    start=time.monotonic();cpu=resource.getrusage(resource.RUSAGE_CHILDREN);proc=None;rc=None
    journal=D/'SUPERVISION.json';entries=json.loads(journal.read_text()) if journal.exists() else []
    command=[PY,'-I','-S','-B',str(D/'boot754.py'),str(D/'worker.py')]+args
    try:
        with (D/'generated'/(label+'.log')).open('wb') as log:
            if label=='probe':
                proc=subprocess.Popen(command,cwd=D,env=env,stdout=subprocess.PIPE,stderr=log)
                first=proc.stdout.readline();second=proc.stdout.readline();log.write(first+second);log.flush()
                assert b'ENTRY' in first and b'OWNED_PROBE_READY' in second
                proc.terminate();tail,_=proc.communicate(timeout=10);log.write(tail);rc=proc.returncode
                assert rc==-signal.SIGTERM
            else:
                proc=subprocess.Popen(command,cwd=D,env=env,stdout=log,stderr=subprocess.STDOUT)
                rc=proc.wait(timeout=300)
                assert rc==0,'owned child failed; see '+str(log.name)
    finally:
        if proc is not None and proc.poll() is None:proc.terminate();proc.wait(timeout=10)
        after=resource.getrusage(resource.RUSAGE_CHILDREN)
        entry={'label':label,'command':command,'pid':proc.pid if proc else None,'returncode':proc.returncode if proc else None,
          'collected':proc is not None and proc.returncode is not None,'elapsed':time.monotonic()-start,
          'child_cpu':after.ru_utime+after.ru_stime-cpu.ru_utime-cpu.ru_stime,'disabled_OWN_names':disabled,'descendants_created':0}
        entries.append(entry);write(journal,entries);print(json.dumps(entry),flush=True)
if __name__=='__main__':main()
