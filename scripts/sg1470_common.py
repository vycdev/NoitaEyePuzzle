"""Local paths and clock for the sealed STRUCTGATE716 puzzle trial."""
import os
from pathlib import Path
import shutil
import signal
import subprocess

from lb1394_common import ROOT, awake, load, pin, utc, verify_pin, write
import rv1454_common as guard

WORK = ROOT / "generated/sg1470"
OUT = ROOT / "results/structgate716_1470_20261119"
START = OUT / "START.json"
INPUTS = WORK / "solver_inputs"
ASSETS = ROOT / "results/freshgate716c_1412_20261118/generated/intake/assets"
FG = ROOT / "results/freshgate716c_1412_20261118"
LF = ROOT / "results/layoutfam_1458_20261119"
ST = ROOT / "results/styleen29_1468_20261119"
CL = ROOT / "results/clauselean_1466_20261119"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
PLANTS = ("en0", "en1", "fi0", "fi1")
CASES = (*PLANTS, "null_en0")
CAP = 1200
TEXT_LIMIT = 400
LIMIT = 12600
ENGINE_WAIT = 4500
RECEIPTS = (OUT / "PROTOCOL.json", OUT / "SEALED_INPUTS.json")
PYTHON = "/Users/vycdev/eyeloop/venv/bin/python"


def setup():
    tmp, cache = WORK / "tmp", WORK / "cache"
    for path in (OUT, INPUTS, tmp, cache):
        path.mkdir(parents=True, exist_ok=True)
    for key in ("TMPDIR", "TMP", "TEMP"):
        os.environ[key] = str(tmp)
    os.environ["XDG_CACHE_HOME"] = str(cache)
    os.environ["CLANG_MODULE_CACHE_PATH"] = str(cache / "clang")
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    for key in ("OMP", "OPENBLAS", "MKL", "VECLIB_MAXIMUM", "NUMEXPR", "BLIS"):
        os.environ[key + "_NUM_THREADS" if key != "VECLIB_MAXIMUM" else key + "_THREADS"] = "1"
    guard.WORK, guard.OUT, guard.START, guard.LIMIT = WORK, OUT, START, LIMIT
    guard.ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)

    def interrupt(signum, frame):
        raise KeyboardInterrupt(f"Received signal {signum}")

    for signum in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(signum, interrupt)


def remaining():
    return LIMIT - (awake() - load(START)["awake_clock"])


def checkpoint(name, **data):
    clock = remaining()
    row = dict(utc=utc(), awake_seconds=LIMIT - clock, remaining_seconds=clock,
               free_bytes=shutil.disk_usage(ROOT).free, **data)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), f'{row["awake_seconds"]:.1f}s', flush=True)
    if clock <= 0:
        raise TimeoutError("Measured awake deadline reached")
    return row


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=60)


def committed(path, revision="HEAD"):
    rel = path.relative_to(ROOT)
    if git("show", f"{revision}:{rel}") != path.read_bytes():
        raise ValueError(f"Commit does not match {rel}: {revision}")
    return git("log", "-1", "--format=%H", revision, "--", str(rel)).decode().strip()


def checked(spec, base=ROOT):
    path = base / spec["path"]
    verify_pin(spec, path)
    return path


def ensure(condition, message):
    if not condition:
        raise ValueError(message)
