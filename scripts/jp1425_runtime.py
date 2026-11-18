"""One-worker Mac timing and provenance for the JOINT43 puzzle runs."""
import ctypes
import datetime as dt
import os
from contextlib import closing
from pathlib import Path
import select
import shutil
import struct
import subprocess

from lb1394_common import awake, load, pin, utc, write

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/jp1425"
OUT = ROOT / "results/joint43_1425_20261118"
GIB = 1 << 30
HARD = 12600
CLOSE_RESERVE = 120
START_UTC = dt.datetime.fromisoformat("2026-11-18T16:57:49.264619+00:00")
INITIAL_DISK = 96256000000

for directory in (WORK / "tmp", WORK / "cache", WORK / "assets", WORK / "inputs",
                  WORK / "answers", WORK / "runs", OUT):
    directory.mkdir(parents=True, exist_ok=True)

os.environ.update({name: str(WORK / "tmp") for name in ("TMPDIR", "TEMP", "TMP")})
os.environ.update({name: str(WORK / "cache")
                   for name in ("XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH", "PYTHONPYCACHEPREFIX")})
os.environ.update({name: "1" for name in
                   ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                    "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")})

LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")
LIBPROC.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64,
                                ctypes.c_void_p, ctypes.c_int]
LIBPROC.proc_pidinfo.restype = ctypes.c_int


def start():
    regenerate = os.environ.get("JP1425_REGENERATE") == "1"
    path = (WORK / "REGEN_START.json") if regenerate else (OUT / "START.json")
    if not path.exists():
        raw = awake()
        now = dt.datetime.now(dt.timezone.utc)
        start_utc = now if regenerate else START_UTC
        elapsed = (now - start_utc).total_seconds()
        initial = shutil.disk_usage(WORK).free if regenerate else INITIAL_DISK
        write(path, dict(start_utc=start_utc.isoformat(), start_awake=raw - elapsed,
                         sampled_utc=utc(), sampled_clock_uptime_raw=raw,
                         initial_free_bytes=initial, hard_awake_seconds=HARD,
                         workers=1,
                         watchdog_rss_bytes=4 * GIB, solver_disk_floor_bytes=6 * GIB))
    return load(path)["start_awake"]


def clock(label, **fields):
    return dict(label=label, utc=utc(), awake_seconds=awake()-start(),
                free_bytes=shutil.disk_usage(WORK).free, **fields)


def event(label, **fields):
    import json
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        stream.write(json.dumps(clock(label, **fields), sort_keys=True) + "\n")


def checkpoint(label, **fields):
    data = clock(label, **fields)
    write(OUT / f"{label}.json", data)
    print(f"{label} at {data['awake_seconds']:.1f} awake seconds", flush=True)
    return data


def begin(stage, deadline=HARD):
    row = checkpoint(f"{stage}_START")
    if row["awake_seconds"] >= deadline:
        raise TimeoutError(f"{stage} reached the awake deadline")


def resident(pid):
    buffer = ctypes.create_string_buffer(256)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buffer, len(buffer))
    return struct.unpack_from("=Q", buffer, 8)[0] if size >= 16 else 0


def timed(tag, argv, seconds, deadline=HARD-CLOSE_RESERVE, grace=8):
    free = shutil.disk_usage(WORK).free
    if free < 6 * GIB:
        raise RuntimeError(f"{tag} free disk below 6 GiB: {free}")
    launched = awake()
    end = launched + seconds + grace
    if end > start() + deadline:
        raise TimeoutError(f"{tag} has less than its frozen budget plus reap reserve")
    logfile = WORK / "runs" / f"{tag}.log"
    reason = None
    peak = 0
    us = None
    event("prelaunch", tag=tag, cap_seconds=seconds, checked_free_bytes=free)
    with logfile.open("w") as stream, subprocess.Popen(
            list(map(str, argv)), cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT) as child:
        try:
            event("launch", tag=tag, pid=child.pid, cap_seconds=seconds, checked_free_bytes=free)
            with closing(select.kqueue()) as queue:
                change = select.kevent(child.pid, filter=select.KQ_FILTER_PROC,
                                       flags=select.KQ_EV_ADD | select.KQ_EV_ONESHOT,
                                       fflags=select.KQ_NOTE_EXIT)
                try:
                    events = queue.control([change], 1, 0)
                except ProcessLookupError:
                    events = (True,)
                while not events:
                    peak = max(peak, resident(child.pid))
                    remaining = end - awake()
                    if peak >= 4 * GIB or remaining <= 0:
                        reason = "memory" if peak >= 4 * GIB else "time"
                        try:
                            child.kill()
                        except ProcessLookupError:
                            pass
                        break
                    events = queue.control([], 1, min(0.5, remaining))
            _, status, us = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(status)
        finally:
            if child.returncode is None:
                child.kill()
                child.wait()
    if us.ru_maxrss >= 4 * GIB:
        reason = "memory"
    result = dict(tag=tag, returncode=child.returncode, watchdog=reason,
                  seconds=awake()-launched, cpu_seconds=us.ru_utime+us.ru_stime,
                  sampled_rss_bytes=peak, peak_rss_bytes=us.ru_maxrss,
                  checked_free_bytes=free, argv=list(map(str, argv)), log=pin(logfile))
    checkpoint(f"CHILD_{tag}", **result)
    if child.returncode and reason is None:
        raise RuntimeError(f"{tag}: {logfile.read_text()[-1800:]}")
    if seconds >= 30 and result["seconds"] >= 1 and peak == 0:
        raise RuntimeError(f"{tag}: own-child RSS sampler unavailable")
    return result
