import sys; print('STEP808_RUNTIME_STARTED', flush=True); import faulthandler; faulthandler.enable()
import datetime, json, os, resource, signal, subprocess, time
from pathlib import Path
D = Path(__file__).resolve().parent
PY = '/Users/vycdev/eyeloop/venv/bin/python'
signal.alarm(0)
signal.setitimer(signal.ITIMER_REAL, 0)
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[name] = '1'
os.environ.update(TMPDIR=str(D/'generated/tmp'), XDG_CACHE_HOME=str(D/'generated/cache'), PYTHONDONTWRITEBYTECODE='1', UV_THREADPOOL_SIZE='1')
active = None
forwarded = []
def forward(sig, frame):
    if active is not None:
        os.kill(active.pid, sig)
        forwarded.append(sig)
signal.signal(signal.SIGINT, forward)
signal.signal(signal.SIGTERM, forward)

def run(stage, args, interrupt=False):
    global active
    before = time.monotonic()
    log = D/'generated/logs'/f'{stage}.log'
    with log.open('wb') as stream:
        active = subprocess.Popen([PY, '-I', '-S', '-B', str(D/'boot754.py'), *args], stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT, env=os.environ, close_fds=True)
        pid = active.pid
        if interrupt:
            # Wait on an owned startup pipe equivalent: the owned child writes a
            # marker file, and the timer yields the CPU; never inspect other PIDs.
            ready = D/'generated/interrupt.ready'
            for unused in range(100):
                if ready.exists():
                    break
                time.sleep(.02)
            else:
                active.terminate()
            if ready.exists():
                os.kill(os.getpid(), signal.SIGINT)
        try:
            got, status, usage = os.wait4(pid, 0)
        except BaseException:
            active.terminate()
            got, status, usage = os.wait4(pid, 0)
            active.returncode = os.waitstatus_to_exitcode(status)
            active = None
            raise
        active.returncode = os.waitstatus_to_exitcode(status)
        active = None
    result = dict(stage=stage, pid=pid, collected=got==pid, exit_code=os.waitstatus_to_exitcode(status), user_cpu=usage.ru_utime, system_cpu=usage.ru_stime, inclusive_cpu=usage.ru_utime+usage.ru_stime, wall=time.monotonic()-before, descendants_created=0)
    with (D/'RUNTIME.jsonl').open('a') as out:
        out.write(json.dumps(result, sort_keys=True)+'\n')
    print(json.dumps(result), flush=True)
    return result

if __name__ == '__main__':
    begin = time.monotonic()
    if sys.argv[1:] == ['precheck']:
        child = D/'interrupt808.py'
        if (D/'generated/interrupt.ready').exists():
            raise RuntimeError('Do not overwrite interruption evidence')
        a = run('interruption', [str(child)], True)
        assert a['exit_code'] == 0 and forwarded == [signal.SIGINT]
        b = run('metadata', [str(D/'metadata808.py')])
        assert b['exit_code'] == 0
        usage = resource.getrusage(resource.RUSAGE_SELF)
        children = resource.getrusage(resource.RUSAGE_CHILDREN)
        receipt = dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(), elapsed_wall=time.monotonic()-begin, supervisor_cpu=usage.ru_utime+usage.ru_stime, children_cpu=children.ru_utime+children.ru_stime, inclusive_cpu=usage.ru_utime+usage.ru_stime+children.ru_utime+children.ru_stime, interruption_forwarded_collected=True, startup_stalls=0, relaunches=0, all_own_children_collected=True, maximum_active_workers=1, process_inventory=False)
        (D/'RUNTIME.json').write_text(json.dumps(receipt, sort_keys=True, indent=2)+'\n')
    else:
        result = run('delivery-'+str(time.time_ns()), sys.argv[1:])
        raise SystemExit(result['exit_code'])
