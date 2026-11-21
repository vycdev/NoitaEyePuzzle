"""Task-owned paths, pinned history and timed children for TIECORROB360."""
import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

WORK = Path("generated/cr1558")
OUT = Path("results/tiecorrob360_1558_20261121")
OLD = Path("results/tiecore360_1549_20261121")
DEV = Path("results/tieblind360_1553_20261121")
TRIMMED = Path("results/tietrim360_1554_20261121")
CORE = Path("results/tiecore_1310_20261111")
GEOMETRY = Path("results/eyegeom_1279_20261110/EYE_GEOMETRY.json")
CONSTRUCTION = Path("results/copytie29_1544_20261121/INPUTS.json")
CONTRACT = Path("results/editcells_1267_20261110/REPAIRED_CONTRACT.json")
PY = Path.home() / "eyeloop/venv/bin/python"
SCRIPT = Path("scripts/cr1558_run.py")
PLANTS = ("en0", "en1", "fi1", "fi0")
PREFIXES = (34, 36, 42, 35, 48, 43, 41, 41, 40)
READERS = [29 * x // 27 for x in range(27)]
CAP = 1200
REPAIR_LIMIT = 5000
GIB = 1 << 30
CLOSEOUT = 180

for folder in ("tmp", "cache", "inputs", "outputs", "answers", "ties", "repairs", "certificates", "assets"):
    (WORK / folder).mkdir(exist_ok=True, parents=True)
for k in ("TMPDIR", "TMP", "TEMP"):
    os.environ[k] = str((WORK / "tmp").resolve())
for k in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH"):
    os.environ[k] = str((WORK / "cache").resolve())
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
          "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS",
          "RAYON_NUM_THREADS", "UV_THREADPOOL_SIZE"):
    os.environ[k] = "1"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
os.environ["PYTHONHASHSEED"] = "0"
ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)

from cn1420_run import resident
from lb1394_common import awake, utc
from sc1409_replay_io import pin, read, verify, write

CLOCK = read(WORK / "clock.json")
START = CLOCK["awake_start"]
END = START + 12600


def checkpoint(name, **fields):
    now = awake()
    assert now < END, "Awake limit"
    row = dict(utc=utc(), awake_seconds=round(now - START, 3),
               remaining_seconds=round(END - now, 3), free_bytes=shutil.disk_usage(WORK).free, **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def ensure_launch(cap, deadline):
    free = shutil.disk_usage(WORK).free
    if free < 6 * GIB:
        raise RuntimeError(f"Free disk below 6 GiB ({free} bytes)")
    if awake() + cap > deadline:
        raise RuntimeError(f"{deadline - awake():.1f}s remain for a {cap}s child")
    return free


def child(label, cap, command, deadline=END - CLOSEOUT, checked=True):
    free = ensure_launch(cap, deadline)
    launched = awake()
    argv = list(map(str, command(launched) if callable(command) else command))
    log = WORK / "tmp" / f"{label}.log"
    launched_utc = utc()
    peak, watchdog = 0, None
    with log.open("w") as stream:
        proc = subprocess.Popen(argv, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                peak = max(peak, resident(proc.pid))
                waited, status, metrics = os.wait4(proc.pid, os.WNOHANG)
                if waited:
                    break
                if peak >= 4 * GIB or awake() >= launched + cap:
                    watchdog = "memory" if peak >= 4 * GIB else "time"
                    proc.kill()
                    _, status, metrics = os.wait4(proc.pid, 0)
                    break
                time.sleep(.20)
            proc.returncode = os.waitstatus_to_exitcode(status)
        finally:
            if proc.returncode is None:
                proc.kill()
                proc.wait()
    peak = max(peak, metrics.ru_maxrss)
    if peak >= 4 * GIB:
        watchdog = "memory"
    row = dict(command=argv, launched_utc=launched_utc, budget_seconds=cap,
               awake_seconds=round(awake() - launched, 6), cpu_seconds=metrics.ru_utime + metrics.ru_stime,
               free_bytes_before=free, peak_rss_bytes=peak, watchdog=watchdog,
               returncode=proc.returncode, reaped=True, log=pin(log))
    write(WORK / "outputs" / f"{label}.timing.json", row)
    if checked and (proc.returncode or watchdog):
        raise RuntimeError(f"{label}: {row}\n{log.read_text()[-2500:]}")
    return row


def interrupted(signum, _frame):
    raise RuntimeError(f"Run interrupted by signal {signum}")


signal.signal(signal.SIGTERM, interrupted)


def invoke(label, cap, action, *args, **kwargs):
    return child(label, cap, [PY, "-B", SCRIPT, action, *args], **kwargs)


def canonical(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def git_pin(path, revision):
    ensure_launch(20, END)
    git = subprocess.run(["git", "show", f"{revision}:{path}"], check=True, capture_output=True, timeout=20)
    current = pin(path)
    assert current["sha256"] == sha256(git.stdout).hexdigest(), path
    return current


def local_copy(spec):
    source = Path(spec["path"])
    assert source.parts[:2] in {("generated", x) for x in ("tb1553", "tc1549", "tt1554")}
    local = WORK / "historical" / Path(*source.parts[1:])
    if not local.exists():
        local.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, local)
    return verify(dict(spec, path=str(local)))


def local_case(path):
    from cl1466_engine import load_case
    case = load_case(path)
    case.lm, case.source_model = (str(WORK / "assets" / Path(p).name)
                                  for p in (case.lm, case.source_model))
    return case
