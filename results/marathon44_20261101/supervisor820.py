print('ENTRY820_SUPERVISOR', flush=True)
import faulthandler
import signal
faulthandler.enable()
signal.alarm(0)
import os
import sys
from pathlib import Path
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
os.environ.update(TMPDIR=str(D/'generated/tmp'), XDG_CACHE_HOME=str(D/'generated/cache'))
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[key] = '1'
import datetime
import json
import resource
import selectors
import subprocess
import time

PYTHON = '/Users/vycdev/eyeloop/venv/bin/python'
BOOT = D.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py'


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def cpu(who):
    r = resource.getrusage(who)
    return r.ru_utime+r.ru_stime


def main():
    label, mode, *args = sys.argv[1:]
    cmd = [PYTHON, '-I', '-S', '-B', str(BOOT), str(D/'worker820.py'), mode, *args]
    started = utc()
    owned, forwarded, relaunches = [], 0, 0
    for attempt in range(3):
        before_child = cpu(resource.RUSAGE_CHILDREN)
        beginning = time.monotonic()
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL, start_new_session=True, cwd=D.parents[1])
        def forward(signum, frame):
            nonlocal forwarded
            if proc.poll() is None:
                proc.send_signal(signum)
                forwarded += 1
        signal.signal(signal.SIGTERM, forward)
        signal.signal(signal.SIGINT, forward)
        sel = selectors.DefaultSelector()
        sel.register(proc.stdout, selectors.EVENT_READ)
        logpath = D/'generated'/f'{label}.attempt{attempt}.log'
        entry, ready, killed, buffer = False, False, False, b''
        with logpath.open('wb') as log:
            while sel.get_map():
                for key, event in sel.select(timeout=0.25):
                    chunk = os.read(key.fileobj.fileno(), 65536)
                    if not chunk:
                        sel.unregister(key.fileobj)
                        continue
                    log.write(chunk)
                    log.flush()
                    buffer += chunk
                    entry = entry or b'ENTRY820_WORKER' in buffer
                    if mode == 'interrupt' and b'READY820_INTERRUPT' in buffer and not ready:
                        ready = True
                        # Same own-handle forwarding handler used for a real interruption.
                        forward(signal.SIGTERM, None)
                elapsed = time.monotonic()-beginning
                if not entry and elapsed >= 90 and proc.poll() is None:
                    proc.terminate()
                    killed = True
                if elapsed >= 600 and proc.poll() is None:
                    proc.kill()
                    killed = True
            returncode = proc.wait()
        proc.stdout.close()
        sel.close()
        child_cpu = cpu(resource.RUSAGE_CHILDREN)-before_child
        stalled = killed and not entry and child_cpu < 1
        owned.append({'attempt': attempt, 'pid_owned_handle_only': proc.pid, 'entry': entry,
                      'ready': ready, 'returncode': returncode, 'collected': True,
                      'child_cpu_s': child_cpu, 'wall_s': time.monotonic()-beginning,
                      'startup_stall': stalled, 'log': str(logpath.relative_to(D))})
        if stalled and attempt < 2:
            relaunches += 1
            continue
        break
    result = {'label': label, 'mode': mode, 'start_utc': started, 'end_utc': utc(), 'owned': owned,
              'forwarded': forwarded, 'relaunches': relaunches, 'worker_descendants_by_construction': 0,
              'supervisor_self_cpu_s': cpu(resource.RUSAGE_SELF),
              'children_cpu_s': cpu(resource.RUSAGE_CHILDREN)}
    result['inclusive_cpu_s'] = result['supervisor_self_cpu_s']+result['children_cpu_s']
    with (D/'generated/RUNTIME.jsonl').open('a') as log:
        log.write(json.dumps(result, sort_keys=True)+'\n')
    print(json.dumps(result, sort_keys=True), flush=True)
    last = owned[-1]
    good = (last['ready'] and last['returncode'] == -signal.SIGTERM and forwarded == 1) if mode == 'interrupt' else last['returncode'] == 0
    return 0 if good else 1


if __name__ == '__main__':
    sys.exit(main())
