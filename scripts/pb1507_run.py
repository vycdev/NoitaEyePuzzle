"""Clock, pins and single-child watchdog for the proof-gated Noita panel."""
from datetime import datetime, timezone
from hashlib import file_digest
import ctypes
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/pb1507"
OUT = ROOT / "results/proofblind_1507_20261120"
SCRIPTS = ROOT / "scripts"
PYTHON = Path.home() / "eyeloop/venv/bin/python"
GIB = 1 << 30
RADIUS = 20
MINIMUM = 1007
LIMIT = 14400


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat()


def read(path):
    return json.loads(Path(path).read_bytes())


def write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".writing")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    temp.replace(path)


def pin(path):
    path = Path(path)
    path = path.resolve()
    relative = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
    with path.open("rb") as stream:
        return dict(path=str(relative), bytes=os.fstat(stream.fileno()).st_size,
                    sha256=file_digest(stream, "sha256").hexdigest())


def verify(spec):
    path = ROOT / spec["path"]
    actual = pin(path)
    assert (actual["bytes"], actual["sha256"]) == (spec["bytes"], spec["sha256"]), spec
    return path


START = read(OUT / "START.json")
START_AWAKE = START["anchor_awake"] - (
    datetime.fromisoformat(START["anchor_utc"]) - datetime.fromisoformat(START["utc"])
).total_seconds()


def environment():
    for path in (WORK / "tmp", WORK / "cache"):
        path.mkdir(parents=True, exist_ok=True)
    for name in ("TMP", "TEMP", "TMPDIR"):
        os.environ[name] = str(WORK / "tmp")
    for name in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH"):
        os.environ[name] = str(WORK / "cache")
    for name in ("OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS",
                 "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[name] = "1"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.dont_write_bytecode = True
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def remaining():
    return START_AWAKE + LIMIT - awake()


def headroom(seconds=0):
    free = shutil.disk_usage(ROOT).free
    if free < 6 * GIB or remaining() < seconds:
        raise RuntimeError(f"{remaining():.1f} awake seconds and {free / GIB:.2f} GiB available")
    return free


def checkpoint(tag, **row):
    entry = dict(utc=utc(), awake_seconds=round(LIMIT - remaining(), 3),
                 remaining_seconds=round(remaining(), 3), free_bytes=shutil.disk_usage(ROOT).free, **row)
    write(OUT / (tag + ".json"), entry)
    print(f"{tag} {row.get('status', '')} at {entry['awake_seconds']:.1f}s", flush=True)
    return entry


def child(directory, cap, command, *, cwd=ROOT):
    from cn1420_run import resident

    free = headroom(cap + 120)
    directory.mkdir(parents=True, exist_ok=False)
    log = directory / "log"
    started, launched = awake(), utc()
    argv = [str(x) for x in command(started)]
    write(directory / "launch.json", dict(argv=argv, utc=launched, cap=cap))
    reason = None
    peak = 0
    with log.open("wb") as stream:
        proc = subprocess.Popen(argv, cwd=cwd, stdout=stream, stderr=stream,
                                stdin=subprocess.DEVNULL)
    try:
        while True:
            peak = max(peak, resident(proc.pid))
            pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                break
            if peak >= 4 * GIB or awake() - started >= cap:
                reason = "memory" if peak >= 4 * GIB else "time"
                proc.kill()
                pid, status, usage = os.wait4(proc.pid, 0)
                break
            time.sleep(.2)
        proc.returncode = os.waitstatus_to_exitcode(status)
    finally:
        if proc.returncode is None:
            proc.kill()
            proc.wait()
    peak = max(peak, usage.ru_maxrss)
    if peak >= 4 * GIB:
        reason = "memory"
    receipt = dict(argv=argv, launched_utc=launched, budget_seconds=cap, reaped=True,
                   returncode=proc.returncode, watchdog=reason, awake_seconds=round(awake()-started, 4),
                   free_bytes_before=free, peak_rss_bytes=peak, log=pin(log))
    write(directory / "child.json", receipt)
    return receipt


def clean(timing):
    if timing["returncode"] or timing["watchdog"]:
        raise RuntimeError(f"Required worker failed: {timing}")


def interrupt(sig, _):
    raise KeyboardInterrupt(f"Received signal {sig}")


if __name__ == "__main__":
    environment()
    action, = sys.argv[1:]
    for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(sig, interrupt)
    if action == "toys":
        output = WORK / "toys.json"
        expected = read(ROOT / "results/proofsel_1474_20261119/FREEZE.json")
        for spec in expected["implementation"]:
            verify(spec)
        watch = child(WORK / "toy_child", 600,
                      lambda _: [PYTHON, "-B", SCRIPTS / "pf1474_toys.py", output])
        clean(watch)
        actual = read(output)
        prior = read(ROOT / "results/proofsel_1474_20261119/TOYS.json")
        assert actual == {key: prior[key] for key in actual}
        checkpoint("TOYS", **actual, child=watch)
    else:
        if action == "stage0":
            from pb1507_archive import stage0 as run
        elif action == "archive":
            from pb1507_archive import stage1 as run
        else:
            from pb1507_fresh import actions
            run = actions[action]
        try:
            run()
        except Exception as error:
            checkpoint(action.upper() + "_ERROR", status="ERROR", error=repr(error))
            raise
