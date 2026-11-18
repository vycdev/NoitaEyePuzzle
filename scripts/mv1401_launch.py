"""Single-child awake-time harness for MOVE83, including disk and exit receipts."""
from contextlib import closing
from datetime import datetime, timezone
import ctypes
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import time

WORK = Path('generated/mv1401').resolve()
OUT = Path('results/move83_1401_20261118').resolve()
REPLAY = os.environ.get('MV1401_REPLAY')
if REPLAY:
    if not re.fullmatch(r'[A-Za-z0-9_-]+', REPLAY):
        raise ValueError('invalid MV1401_REPLAY tag')
    WORK = WORK / 'replays' / REPLAY
    OUT = WORK / 'receipts'

HARD = 12_600


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def initialize():
    start = OUT / 'START.json'
    if not start.exists():
        for path in ('generated/sf1397', 'generated/nm1399', 'generated/fq1395',
                     '/Users/vycdev/code/NoitaEyePuzzle/generated/nc1393/fast.cpp'):
            if not Path(path).exists():
                raise FileNotFoundError(path)
        utc, start_awake = datetime.now(timezone.utc).isoformat(), awake()
        for directory in (WORK / 'tmp', WORK / 'cache', WORK / 'inputs', WORK / 'outputs', OUT):
            directory.mkdir(parents=True, exist_ok=True)
        Path('generated/mv1401/.gitignore').write_text('*\n')
        start.write_text(json.dumps(dict(utc=utc, awake_start=start_awake, hard_seconds=HARD,
                                         worker_count=1, disk_free_bytes=shutil.disk_usage(WORK).free),
                                    indent=2) + '\n')
    return json.loads(start.read_text())['awake_start']


START = initialize()


def log(event, **fields):
    record = dict(event=event, utc=datetime.now(timezone.utc).isoformat(),
                  awake_seconds=awake() - START, **fields)
    with (OUT / 'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(record) + '\n')
    return record


def checkpoint(name, **fields):
    headline = {key: fields[key] for key in ('status', 'tag') if key in fields}
    record = log(name, **headline)
    record.update(fields)
    (OUT / f'{name}.json').write_text(json.dumps(record, indent=2) + '\n')


def run(tag, args, cap, deadline=HARD):
    disk = shutil.disk_usage(WORK).free
    if disk < 1 << 30:
        raise RuntimeError(f'{tag}: free disk below 1 GiB')
    if awake() + cap + 8 > START + deadline:
        raise TimeoutError(f'{tag}: insufficient awake budget for {cap}s')
    for name in ('TMPDIR', 'TMP', 'TEMP', 'XDG_CACHE_HOME', 'CLANG_MODULE_CACHE_PATH'):
        os.environ[name] = str(WORK / ('tmp' if name in ('TMPDIR', 'TMP', 'TEMP') else 'cache'))
    os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1')
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    logfile = WORK / 'tmp' / f'{tag}.log'
    start = awake()
    with logfile.open('w') as log_output, subprocess.Popen(
            [str(item) for item in args], stdout=log_output, stderr=subprocess.STDOUT) as child:
        log('child_start', tag=tag, cap=cap, disk_free_bytes=disk, pid=child.pid)
        killed = False
        try:
            import select
            with closing(select.kqueue()) as queue:
                event = select.kevent(child.pid, filter=select.KQ_FILTER_PROC,
                                      flags=select.KQ_EV_ADD | select.KQ_EV_ONESHOT,
                                      fflags=select.KQ_NOTE_EXIT)
                try:
                    events = queue.control([event], 1, 0)
                    while not events:
                        remaining = cap + 5 - (awake() - start)
                        if remaining <= 0:
                            child.kill()
                            killed = True
                            break
                        events = queue.control([], 1, min(remaining, 2))
                except ProcessLookupError:
                    pass
            _, status, usage = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(status)
        finally:
            if child.returncode is None:
                child.kill()
                child.wait()
            log('child_reaped', tag=tag, pid=child.pid, returncode=child.returncode, killed=killed)
    if child.returncode:
        raise RuntimeError(f'{tag}: {child.returncode}: {logfile.read_text()[-2000:]}')
    return dict(awake_seconds=awake() - start, peak_rss_bytes=usage.ru_maxrss,
                cpu_seconds=usage.ru_utime + usage.ru_stime)


if __name__ == '__main__':
    from mv1401_profile import profile_sources
    log('stage0_start')
    profile_sources(WORK)
    run('profile_build', ['clang++', '-O3', '-std=c++17', '-Wno-deprecated-declarations',
                          '-I', 'scripts', WORK / 'profile.cpp', '-o', WORK / 'profile'], 80, 1200)
    target = WORK / 'outputs/profile.json'
    usage = run('profile', [WORK / 'profile', WORK / 'inputs/profile.txt', target], 120, 1200)
    profile = (WORK / 'tmp/profile.log').read_text().split('PROFILE ')[-1].split()
    total, *values = map(int, profile)
    baseline = json.loads(target.read_text())
    phases = dict(zip(('row_sync', 'permutation_matching_and_singletons', 'trail_undo',
                       'frontier_copy', 'composition'), zip(values[::2], values[1::2])))
    phases = {name: dict(seconds=ns / 1e9, calls=calls, seconds_per_node=ns / 1e9 / baseline['nodes'])
              for name, (ns, calls) in phases.items()}
    checkpoint('PROFILE', timing=usage, total_profile_seconds=total / 1e9, phases=phases,
               nodes=baseline['nodes'], root_seconds=baseline['root_seconds'],
               depth=baseline['maximum_depth'], certificates=baseline['certified_completions'])
