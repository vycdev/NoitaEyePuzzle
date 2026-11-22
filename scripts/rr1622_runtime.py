"""Single-child awake-time and memory limits for the opened benchmark."""
import os
import resource
import shutil
import signal
import subprocess
from time import sleep

from fm1577_common import GIB, PYTHON, ROOT, awake, read, utc, write
from hr1604_runtime import pin
from wd1579_run import resident

WORK = ROOT / 'generated/rr1622'
OUT = ROOT / 'results/rowrefine29_1622_20261122'
LIMIT, RESERVE = 7200, 180


def elapsed():
    return awake() - read(OUT / 'START.json')['awake_origin']


def checkpoint(stage, **fields):
    spent = elapsed()
    write(OUT / f'{stage}.json', dict(utc=utc(), awake_seconds=round(spent, 3),
                                      remaining_seconds=round(LIMIT-spent, 3), **fields))
    print(stage, fields.get('status', ''), round(spent, 2), flush=True)


def disk():
    free = shutil.disk_usage(WORK).free
    if free < 6 * GIB:
        raise OSError(f'Free disk {free} bytes is below 6 GiB')
    return free


def before(stage, required=0):
    if LIMIT - elapsed() < required + RESERVE:
        raise TimeoutError(f'{stage} needs {required} seconds plus {RESERVE} for closeout')
    checkpoint(f'{stage}_START', status='RUNNING', disk_free_bytes=disk(),
               reserved_stage_seconds=required)


def environment():
    env = os.environ.copy()
    env.update({name: str(WORK / 'tmp') for name in ('TMPDIR', 'TEMP', 'TMP')})
    env.update({f'{name}_NUM_THREADS': '1' for name in
                ('OMP', 'OPENBLAS', 'MKL', 'BLIS', 'NUMEXPR', 'RAYON')})
    env.update(PYTHONHASHSEED='0', PYTHONDONTWRITEBYTECODE='1', VECLIB_MAXIMUM_THREADS='1',
               MallocSpaceEfficient='1', XDG_CACHE_HOME=str(WORK / 'cache'),
               PYTHONPYCACHEPREFIX=str(WORK / 'cache/pyc'))
    return env


def timed(tag, cap, script, *args):
    output, record = WORK / f'runs/{tag}.json', OUT / f'RUN_{tag}.json'
    if record.exists():
        run = read(record)
        assert not run['output'] or pin(output) == run['output']
        return run, read(output) if output.exists() else {}
    if cap + RESERVE > LIMIT - elapsed():
        raise TimeoutError(f'Time remaining cannot fit {tag} at its frozen {cap}-second cap')
    log = WORK / f'logs/{tag}.log'
    assert not output.exists(), output
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    free = disk()
    started, stamp = awake(), utc()
    stop = started + cap
    command = [str(PYTHON), '-B', str(ROOT / 'scripts' / script), str(output), str(stop), *map(str, args)]
    with log.open('x') as stream:
        proc = subprocess.Popen(command, env=environment(), stdout=stream, stderr=subprocess.STDOUT)
    peak, reason = 0, None
    try:
        while True:
            pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            peak = max(peak, resident(proc.pid))
            if peak >= 4 * GIB:
                reason = 'MEMORY_CAP'
            elif awake() >= stop:
                reason = 'TIME_CAP'
            if reason:
                proc.kill()
                _, status, usage = os.wait4(proc.pid, 0)
                break
            sleep(.1)
    except BaseException:
        proc.kill()
        _, status, _ = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(status)
        raise
    proc.returncode = os.waitstatus_to_exitcode(status)
    peak = max(peak, usage.ru_maxrss)
    raw = read(output) if output.exists() else {}
    disposition = 'MEMORY_CAP' if peak >= 4 * GIB else reason or (
        'ERROR' if proc.returncode else raw.get('status', 'ERROR'))
    receipt = dict(tag=tag, status=disposition, cap_seconds=cap, awake_seconds=round(awake()-started, 3),
                   cpu_seconds=round(usage.ru_utime+usage.ru_stime, 3), peak_rss_bytes=peak,
                   started_utc=stamp, ended_utc=utc(), reaped=True, exit=proc.returncode,
                   disk_free_bytes=free, script=script, output=pin(output) if output.exists() else None,
                   last_worker_status=raw.get('status'), log=pin(log))
    for field in ('sat', 'build_seconds', 'build_cpu_seconds', 'elapsed_seconds', 'solve_seconds',
                  'solve_cpu_seconds', 'initial_cnf', 'current_cnf', 'first_prefix_witness_seconds',
                  'candidates', 'first_relaxed_proposal_seconds', 'restorations', 'row_plan',
                  'conflict', 'endings_found', 'seed_legal', 'first_seconds', 'rule'):
        if field in raw:
            receipt[field] = raw[field]
    write(record, receipt)
    print(tag, disposition, receipt['awake_seconds'], receipt['cpu_seconds'], flush=True)
    if disposition == 'ERROR':
        raise RuntimeError(f'{tag}: {disposition}\n{log.read_text()[-3000:]}')
    return receipt, raw


def interrupt(_signum, _frame):
    raise InterruptedError('Controller terminated')


signal.signal(signal.SIGTERM, interrupt)
