"""Shared local pins, awake clock, and child guard for READERS716."""
import ctypes
import datetime
import os
import shutil
import signal
import subprocess
import time

from lb1394_common import ROOT, awake, load, pin, verify_pin, write

WORK = ROOT / 'generated/rd1452'
OUT = ROOT / 'results/readers716_1452_20261119'
ASSETS = WORK / 'assets'
HISTORY = ROOT / 'results/freshgate716c_1412_20261118'
PYTHON = '/Users/vycdev/eyeloop/venv/bin/python'
CASES = ('en0', 'en1', 'fi0', 'fi1', 'null_en0')
GIB = 1 << 30
LIMIT = 12600
PILOT = 600
PANEL = (1200, 4800)
START = OUT / 'START.json'

LIBPROC = ctypes.CDLL('/usr/lib/libproc.dylib', use_errno=True)
LIBPROC.proc_pid_rusage.argtypes = (ctypes.c_int, ctypes.c_int, ctypes.c_void_p)


def disk():
    return shutil.disk_usage(ROOT).free


def setup():
    for name in ('tmp', 'cache', 'assets', 'packets', 'answers'):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    for name in ('TMPDIR', 'TMP', 'TEMP'):
        os.environ[name] = str(WORK / 'tmp')
    os.environ['XDG_CACHE_HOME'] = str(WORK / 'cache')
    os.environ['CLANG_MODULE_CACHE_PATH'] = str(WORK / 'cache/clang')
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
                 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
        os.environ[name] = '1'


def elapsed():
    return awake() - load(START)['awake_clock']


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def checkpoint(stage, **fields):
    record = dict(utc=utc(), awake_seconds=elapsed(), free_bytes=disk(), **fields)
    write(OUT / f'{stage}.json', record)
    if record['awake_seconds'] >= LIMIT:
        raise TimeoutError('The 12,600-second awake limit was reached')
    return record


def rss(pid):
    # Darwin rusage_info_v0: 16-byte UUID, six uint64 fields, then resident bytes.
    data = (ctypes.c_uint64 * 16)()
    return data[8] if LIBPROC.proc_pid_rusage(pid, 0, data) == 0 else None


def start_child(command, directory, seconds):
    free = disk()
    if free < 6 * GIB:
        raise RuntimeError(f'Free disk below 6 GiB: {free}')
    if seconds + elapsed() > LIMIT:
        raise TimeoutError('Child cap exceeds remaining step budget')
    directory.mkdir(parents=True, exist_ok=True)
    start = awake()
    launch = dict(argv=list(map(str, command)), free_bytes=free, utc=utc(), cap_seconds=seconds)
    write(directory / 'launch.json', launch)
    with (directory / 'log').open('wb') as stream:
        child = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                                 stdout=stream, stderr=stream, start_new_session=True)
    return child, directory, start, launch


def wait_children(active):
    pending = list(active)
    results = {}
    peaks = {}
    try:
        while pending:
            for item in pending[:]:
                child, directory, start, launch = item
                code = child.poll()
                sample = rss(child.pid) if code is None else None
                if sample is not None:
                    peaks[child.pid] = max(sample, peaks.get(child.pid, 0))
                reason = None
                if code is None:
                    if sample is not None and sample >= 4 * GIB:
                        reason = 'RSS_4_GiB'
                    elif awake() - start >= launch['cap_seconds']:
                        reason = 'AWAKE_TIMEOUT'
                    if reason is None:
                        continue
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                code = child.wait()
                record = dict(**launch, pid=child.pid, reaped=True, returncode=code,
                              watchdog=reason, sampled_peak_rss=peaks.get(child.pid, 0),
                              awake_seconds=awake()-start)
                write(directory / 'child.json', record)
                results[directory] = record
                pending.remove(item)
            if pending:
                time.sleep(.25)
    finally:
        for child, _, _, _ in pending:
            if child.poll() is None:
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            child.wait()
    return results


def child(command, directory, seconds):
    return wait_children([start_child(command, directory, seconds)])[directory]


def copy_pin(source, target, spec):
    verify_pin(spec, source)
    shutil.copy2(source, target)
    return verify_pin(spec, target)
