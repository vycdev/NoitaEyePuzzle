"""Awake clock, child watchdog and receipts for DECKLADDER2 practice."""
import ctypes
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

WORK = Path("generated/dl1457")
BUILD = Path("generated/dlb1457")
OUT = Path("results/deckladder2_1457_20261119")
GIB = 1 << 30
HARD = 12600
CLOSE_RESERVE = 180
GRACE = 5
PYTHON = "/Users/vycdev/eyeloop/venv/bin/python"
BINARY = BUILD / "dlb1457"
START_UTC = "2026-11-19T06:56:31+00:00"
START_AWAKE = 594305.912541708
START_FREE = 101200000 * 1024

for directory in ("inputs", "outputs", "tmp", "cache"):
    (WORK / directory).mkdir(parents=True, exist_ok=True)
if not (WORK / ".gitignore").exists():
    (WORK / ".gitignore").write_text("*\n")
OUT.mkdir(parents=True, exist_ok=True)
for variable in ("TMPDIR", "TMP", "TEMP"):
    os.environ[variable] = str((WORK / "tmp").resolve())
for variable in ("XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH", "PYTHONPYCACHEPREFIX"):
    os.environ[variable] = str((WORK / "cache").resolve())
for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")
LIBPROC.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64,
                                ctypes.c_void_p, ctypes.c_int]


def utc():
    return datetime.now(timezone.utc).isoformat()


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def load(path):
    return json.loads(Path(path).read_bytes())


def write(path, data):
    path = Path(path)
    temp = WORK / "tmp" / (path.name + ".writing")
    temp.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temp.replace(path)


def start():
    path = OUT / "START.json"
    if not path.exists():
        write(path, dict(start_utc=START_UTC, start_awake=START_AWAKE,
                         first_free_bytes=START_FREE, limit_seconds=HARD, worker_slots=2,
                         clock="CLOCK_UPTIME_RAW sampled with the initial UTC/disk reading"))
    return load(path)


def elapsed():
    return awake() - start()["start_awake"]


def checkpoint(label, **fields):
    row = dict(utc=utc(), awake_seconds=elapsed(), free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{label}.json", row)
    print(label, round(row["awake_seconds"], 2), row.get("status", ""), flush=True)
    return row


def begin(stage):
    assert elapsed() < HARD, "Hard awake deadline"
    return checkpoint(f"{stage}_START", status="STARTED")


def pin(path):
    path = Path(path)
    with path.open("rb") as stream:
        return dict(path=str(path), bytes=path.stat().st_size,
                    sha256=hashlib.file_digest(stream, "sha256").hexdigest())


def verify(spec, path=None):
    actual = pin(path or spec["path"])
    assert (actual["bytes"], actual["sha256"]) == (spec["bytes"], spec["sha256"]), (spec, actual)
    return actual


def native_path(tag, suffix=""):
    return WORK / "outputs" / f"{tag}.json{suffix}"


def iter_lines(path):
    if path.is_file():
        with path.open() as stream:
            yield from map(json.loads, stream)


def lines(path):
    return list(iter_lines(path))


def resident(pid):
    buffer = ctypes.create_string_buffer(256)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buffer, len(buffer))
    return int.from_bytes(buffer.raw[8:16], "little") if size >= 16 else 0


def can_fit(seconds):
    return elapsed() + seconds <= HARD - CLOSE_RESERVE


def kill(process):
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def interrupt(*_):
    raise KeyboardInterrupt("DECKLADDER2 controller interrupted")


def children(jobs):
    """Keep at most two children in flight and reap them on every exit."""
    from collections import deque

    assert jobs and len({tag for tag, _, _ in jobs}) == len(jobs)
    queued, pending, results = deque(jobs), {}, {}
    try:
        while queued or pending:
            while queued and len(pending) < 2:
                tag, argv, seconds = queued.popleft()
                assert can_fit(seconds + GRACE), f"{tag}: hard awake deadline"
                free = shutil.disk_usage(WORK).free
                assert free >= 6 * GIB, f"{tag}: free disk below 6 GiB ({free} bytes)"
                log = WORK / "outputs" / f"{tag}.log"
                args = list(map(str, argv))
                launch = dict(tag=tag, argv=args, free_bytes_before=free, cap_seconds=seconds,
                              launched_utc=utc(), awake_at_launch=elapsed())
                write(WORK / "outputs" / f"{tag}.launch.json", launch)
                print(f"Launch {tag} for {seconds}s with {free / GIB:.2f} GiB free", flush=True)
                started = awake()
                with log.open("w") as stream:
                    process = subprocess.Popen(args, stdout=stream, stderr=subprocess.STDOUT,
                                               start_new_session=True)
                pending[tag] = (process, started, launch, log, 0)
            for tag, (process, started, launch, log, peak) in list(pending.items()):
                peak = max(peak, resident(process.pid))
                pending[tag] = (process, started, launch, log, peak)
                pid, status, usage = os.wait4(process.pid, os.WNOHANG)
                watchdog = None
                if not pid and (peak >= 4 * GIB or awake() - started >= launch["cap_seconds"] + GRACE):
                    watchdog = "memory" if peak >= 4 * GIB else "time"
                    kill(process)
                    pid, status, usage = os.wait4(process.pid, 0)
                if not pid:
                    continue
                process.returncode = os.waitstatus_to_exitcode(status)
                del pending[tag]
                peak = max(peak, usage.ru_maxrss)
                row = dict(**launch, elapsed_seconds=awake() - started, peak_rss_bytes=peak,
                           watchdog="memory" if peak >= 4 * GIB else watchdog,
                           cpu_seconds=usage.ru_utime + usage.ru_stime,
                           returncode=process.returncode, reaped=True, log=pin(log))
                write(WORK / "outputs" / f"{tag}.timing.json", row)
                results[tag] = row
            if pending:
                time.sleep(.2)
    finally:
        for process, *_ in pending.values():
            kill(process)
        for process, *_ in pending.values():
            process.wait()
    return results


def invoke(tag, binary, packet, seconds, *flags):
    args = [binary, packet, native_path(tag), *flags]
    timing = children([(tag, args, seconds)])[tag]
    assert not timing["watchdog"] and timing["returncode"] == 0, timing
    return load(native_path(tag)), timing


def git(*args, check=True, binary=False):
    return subprocess.run(["git", "-c", "pack.threads=1", *args], capture_output=True,
                          text=not binary, check=check, timeout=55)


def committed(revision, path):
    data = git("show", f"{revision}:{path}", binary=True).stdout
    assert Path(path).read_bytes() == data, f"Committed pin mismatch for {path} at {revision}"
    return json.loads(data)


def publish(message, paths):
    git("add", "--", *map(str, paths))
    subprocess.run([PYTHON, "-B", "scripts/check_artifact_budget.py"], check=True, timeout=30)
    git("diff", "--cached", "--check")
    staged = set(git("diff", "--cached", "--name-only").stdout.splitlines())
    assert staged and staged <= set(map(str, paths)), staged
    git("commit", "-m", message)
    while elapsed() < HARD - 30:
        result = git("push", "origin", "main", check=False)
        if result.returncode == 0:
            return git("rev-parse", "HEAD").stdout.strip()
        print(result.stderr.strip(), flush=True)
        if "[rejected]" not in result.stderr:
            raise RuntimeError(result.stderr)
        git("pull", "--rebase", "origin", "main")
    raise TimeoutError("The awake deadline left the local commit unpublished")
