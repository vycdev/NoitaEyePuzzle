"""Time and reap one same-card return practice worker using the Mac awake clock."""
import os
import resource
import shutil
import signal
import subprocess
from time import sleep

from fm1577_common import GIB, PYTHON, ROOT, awake, read, utc, write
from hr1604_runtime import pin
from wd1579_run import resident

WORK = ROOT / 'generated/ro1636'
OUT = ROOT / 'results/returnonly960_1636_20261122'
LIMIT, CLOSEOUT = 7200, 180
MEMORY, DISK = 5 * GIB, 6 * GIB
RECOVERY_LIMIT = 1800


def elapsed():
    return awake() - read(OUT / 'START.json')['awake_origin']


def checkpoint(stage, **fields):
    used = elapsed()
    write(OUT / f'{stage}.json', dict(utc=utc(), awake_seconds=round(used, 3),
                                      remaining_seconds=round(LIMIT-used, 3), **fields))
    print(stage, fields.get('status', ''), round(used, 2), flush=True)


def disk():
    free = shutil.disk_usage(WORK).free
    if free < DISK:
        raise OSError(f'Free disk {free} bytes is below the 6 GiB floor')
    return free


def before(stage, required=0, reserve=CLOSEOUT):
    if LIMIT - elapsed() < required + reserve:
        raise TimeoutError(f'{stage} requires {required} seconds plus {reserve} seconds for closeout')
    checkpoint(stage + '_START', status='RUNNING', free_disk_bytes=disk(),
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


def recovery_dispatched():
    return sum(row['cap_seconds'] for path in OUT.glob('RUN_*.json')
               if (row := read(path))['recovery'])


def timed(tag, cap, script, *args, recovery=False, reserved_after=0):
    if cap + reserved_after + CLOSEOUT > LIMIT - elapsed():
        raise TimeoutError(f'Cannot fit the frozen {tag} cap and remaining stage reserve')
    if recovery:
        if recovery_dispatched() + cap > RECOVERY_LIMIT:
            raise TimeoutError(f'{tag} would exceed the {RECOVERY_LIMIT}-second dispatch budget')
    output = WORK / f'runs/{tag}.json'
    log = WORK / f'logs/{tag}.log'
    assert not output.exists() and not log.exists(), tag
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    free = disk()
    started, stamp = awake(), utc()
    stop = started + cap
    command = [str(PYTHON), '-B', str(ROOT / 'scripts' / script), str(output), str(stop), *map(str, args)]
    with log.open('x') as stream:
        proc = subprocess.Popen(command, env=environment(), stdout=stream, stderr=subprocess.STDOUT)
    peak, reason, next_disk_sample = 0, None, started + 5
    try:
        while True:
            pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            peak = max(peak, resident(proc.pid))
            now = awake()
            if now >= next_disk_sample:
                next_disk_sample = now + 5
                if shutil.disk_usage(WORK).free < DISK:
                    reason = 'DISK_FLOOR'
            if peak >= MEMORY:
                reason = 'MEMORY_CAP'
            elif now >= stop:
                reason = 'TIME_CAP'
            if reason:
                proc.kill()
                _, status, usage = os.wait4(proc.pid, 0)
                break
            sleep(min(.1, max(0, stop-now)))
    except BaseException:
        proc.kill()
        _, status, _ = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(status)
        raise
    proc.returncode = os.waitstatus_to_exitcode(status)
    peak = max(peak, usage.ru_maxrss)
    raw = read(output) if output.exists() else {}
    disposition = ('MEMORY_CAP' if peak >= MEMORY else reason
                   or ('ERROR' if proc.returncode else raw.get('status', 'ERROR')))
    receipt = dict(tag=tag, status=disposition, cap_seconds=cap, recovery=recovery,
                   awake_seconds=round(awake()-started, 3), cpu_seconds=round(usage.ru_utime+usage.ru_stime, 3),
                   peak_rss_bytes=peak, started_utc=stamp, ended_utc=utc(), reaped=True,
                   exit=proc.returncode, free_disk_bytes=free, script=script,
                   output=pin(output) if output.exists() else None, log=pin(log),
                   last_worker_status=raw.get('status'))
    for field in ('sat', 'build_seconds', 'build_cpu_seconds', 'elapsed_seconds', 'solve_seconds',
                  'solve_cpu_seconds', 'initial_cnf', 'current_cnf', 'first_candidate_seconds',
                  'seed_legal', 'endings_found', 'first_seconds', 'rule', 'pool', 'return_only',
                  'initial_assumptions', 'initial_assumed_entries'):
        if field in raw:
            receipt[field] = raw[field]
    write(OUT / f'RUN_{tag}.json', receipt)
    print(tag, disposition, receipt['awake_seconds'], receipt['cpu_seconds'], flush=True)
    if disposition in {'ERROR', 'DISK_FLOOR'}:
        raise RuntimeError(f'{tag}: {disposition}\n{log.read_text()[-3000:]}')
    return receipt, raw


def interrupt(_signum, _frame):
    raise InterruptedError('Controller terminated')


signal.signal(signal.SIGTERM, interrupt)
