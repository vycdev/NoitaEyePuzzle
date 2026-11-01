print('SUPERVISOR_818',flush=True)
import os,sys,signal,subprocess,time,json,resource,math
from pathlib import Path
from datetime import datetime,timezone
D=Path(__file__).resolve().parent
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=D.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py'
def now(): return datetime.now(timezone.utc).isoformat()
def run(stage,target,args):
    receipt=D/f'RUNTIME_{stage}.json'
    if receipt.exists(): raise RuntimeError('stage name already used')
    spent=sum(json.loads(p.read_text())['inclusive_cpu_seconds'] for p in D.glob('RUNTIME_*.json'))
    # All prior scientific children, supervisor tails, and conservative preparation/delivery.
    remaining=600-30-60-spent
    if remaining<10: raise RuntimeError('CPU allocation exhausted')
    start=time.monotonic(); cpu=time.process_time(); launched=now()
    command=[PY,'-I','-S','-B',str(BOOT),str(D/'entry818.py'),str(D/target),*args]
    env=dict(os.environ,CPU_LIMIT_818=str(max(1,math.floor(remaining))))
    log=D/'generated'/f'{stage}.log'; forwarded=[]; child=None
    def forward(sig,frame):
        forwarded.append(sig)
        if child is not None and child.poll() is None: child.send_signal(sig)
    old=signal.signal(signal.SIGTERM,forward)
    with log.open('wb') as stdout:
        child=subprocess.Popen(command,stdout=stdout,stderr=subprocess.STDOUT,env=env,start_new_session=False)
        try:
            if target=='worker818.py' and args and args[0]=='hold':
                # Read only our own log/handle, no process lookup or inventory.
                deadline=time.monotonic()+90
                while b'READY_818' not in log.read_bytes():
                    if time.monotonic()>deadline: raise TimeoutError('readiness')
                    try: child.wait(timeout=.25)
                    except subprocess.TimeoutExpired: continue
                    raise RuntimeError('hold child exited before readiness')
                os.kill(os.getpid(),signal.SIGTERM)
            while True:
                try: child.wait(timeout=90); break
                except subprocess.TimeoutExpired:
                    if b'FIRST_STATEMENT_818' not in log.read_bytes():
                        child.terminate(); child.wait(timeout=10); break
                    # A running, ready own worker is allowed within its CPU cap.
                    if time.monotonic()-start>1800:
                        child.terminate(); child.wait(timeout=10); break
        except BaseException:
            if child.poll() is None: child.terminate()
            child.wait(timeout=10); raise
        finally: signal.signal(signal.SIGTERM,old)
    usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    own=time.process_time()-cpu; child_cpu=usage.ru_utime+usage.ru_stime
    result={'stage':stage,'start_utc':launched,'end_utc':now(),'command':command,
            'wall_seconds':time.monotonic()-start,'child_cpu_seconds':child_cpu,
            'supervisor_cpu_seconds':own,'inclusive_cpu_seconds':child_cpu+own+1,
            'tail_charge_seconds':1,'returncode':child.returncode,'collected':child.poll() is not None,
            'forwarded':forwarded,'first_statement':b'FIRST_STATEMENT_818' in log.read_bytes(),
            'startup_stall':child_cpu<1 and time.monotonic()-start>=90 and b'FIRST_STATEMENT_818' not in log.read_bytes(),
            'log':str(log.relative_to(D)),'relaunches':0}
    receipt.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,sort_keys=True),flush=True)
    if stage=='interrupt':
        assert forwarded==[signal.SIGTERM] and child.returncode==143 and result['collected']
    elif child.returncode: raise SystemExit(child.returncode)
if __name__=='__main__': run(sys.argv[1],sys.argv[2],sys.argv[3:])
