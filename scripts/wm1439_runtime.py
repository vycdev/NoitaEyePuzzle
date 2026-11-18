"""Clock, disk and single-child supervision for WIDEMASK43."""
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

WORK = Path("generated/wm1439")
OUT = Path("results/widemask43_1439_20261118")
GIB = 1 << 30
STAGE0 = 3000
HARD = 10800
CLOSE_RESERVE = 120

for directory in ("inputs", "outputs", "tmp", "cache"):
    (WORK / directory).mkdir(parents=True, exist_ok=True)
for variable in ("TMPDIR", "TMP", "TEMP"):
    os.environ[variable] = str((WORK / "tmp").resolve())
for variable in ("XDG_CACHE_HOME", "CLANG_MODULE_CACHE_PATH", "PYTHONPYCACHEPREFIX"):
    os.environ[variable] = str((WORK / "cache").resolve())
for variable in ("OMP", "OPENBLAS", "MKL", "VECLIB_MAXIMUM", "NUMEXPR", "BLIS"):
    os.environ[f"{variable}_NUM_THREADS" if variable != "VECLIB_MAXIMUM"
               else "VECLIB_MAXIMUM_THREADS"] = "1"
ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")
LIBPROC.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64,
                                ctypes.c_void_p, ctypes.c_int]


def load(path):
    return json.loads(Path(path).read_bytes())


def write(path, data):
    temp = WORK / "tmp" / (Path(path).name + ".writing")
    temp.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temp.replace(path)


def pin(path):
    path = Path(path)
    with path.open("rb") as stream:
        return dict(path=str(path), bytes=path.stat().st_size,
                    sha256=hashlib.file_digest(stream, "sha256").hexdigest())


def verify(spec, path=None):
    actual = pin(path or spec["path"])
    assert (actual["bytes"], actual["sha256"]) == (spec["bytes"], spec["sha256"]), actual
    return actual


def utc():
    return datetime.now(timezone.utc).isoformat()


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def elapsed():
    return awake() - load(OUT / "START.json")["start_awake"]


def checkpoint(label, **fields):
    row = dict(utc=utc(), awake_seconds=elapsed(), free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{label}.json", row)
    print(label, round(row["awake_seconds"], 2), row.get("status", ""), flush=True)
    return row


def resident(pid):
    buffer = ctypes.create_string_buffer(256)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buffer, len(buffer))
    return int.from_bytes(buffer.raw[8:16], "little") if size >= 16 else 0


def interrupt(*_):
    raise KeyboardInterrupt("WIDEMASK43 controller interrupted")


def child(tag, argv, seconds, *, deadline=HARD - CLOSE_RESERVE, grace=5):
    output = WORK / "outputs"
    receipt = output / f"{tag}.timing.json"
    args = list(map(str, argv))
    if receipt.exists():
        saved = load(receipt)
        assert (saved["argv"], saved["cap_seconds"]) == (args, seconds)
        return saved
    free = shutil.disk_usage(WORK).free
    left = deadline - elapsed()
    if free < 6 * GIB:
        raise RuntimeError(f"{tag} below 6 GiB free ({free} bytes)")
    if left < seconds + grace:
        raise TimeoutError(f"{tag} needs {seconds + grace}s with {left:.1f}s left")
    started, launched = awake(), utc()
    peak, watchdog, reaped = 0, None, False
    log = output / f"{tag}.log"
    launch = dict(tag=tag, argv=args, free_bytes_before=free, cap_seconds=seconds,
                  launched_utc=launched, awake_at_launch=elapsed())
    write(output / f"{tag}.launch.json", launch)
    print(f"Launch {tag} for {seconds}s with {free / GIB:.2f} GiB free", flush=True)
    with log.open("w") as stream:
        process = subprocess.Popen(args, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            while True:
                peak = max(peak, resident(process.pid))
                pid, status, usage = os.wait4(process.pid, os.WNOHANG)
                if pid:
                    reaped = True
                    break
                left = seconds + grace - (awake() - started)
                if peak >= 4 * GIB or left <= 0:
                    watchdog = "memory" if peak >= 4 * GIB else "time"
                    os.killpg(process.pid, signal.SIGKILL)
                    _, status, usage = os.wait4(process.pid, 0)
                    reaped = True
                    break
                time.sleep(min(.20, left))
        finally:
            if reaped:
                process.returncode = os.waitstatus_to_exitcode(status)
            else:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
    peak = max(peak, usage.ru_maxrss)
    row = dict(**launch, elapsed_seconds=awake() - started,
               peak_rss_bytes=peak, watchdog="memory" if peak >= 4 * GIB else watchdog,
               cpu_seconds=usage.ru_utime + usage.ru_stime, returncode=process.returncode,
               reaped=True, log=pin(log))
    write(receipt, row)
    return row


def git(*args, check=True):
    return subprocess.run(["git", "-c", "pack.threads=1", *args],
                          capture_output=True, text=True, check=check, timeout=55)


def publish(message, paths):
    git("add", "--", *map(str, paths))
    subprocess.run(["/Users/vycdev/eyeloop/venv/bin/python", "-B",
                    "scripts/check_artifact_budget.py"], check=True, timeout=25)
    git("diff", "--cached", "--check")
    allowed = set(map(str, paths))
    staged = set(git("diff", "--cached", "--name-only").stdout.splitlines())
    assert staged and staged <= allowed, staged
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
