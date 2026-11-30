"""Frozen sources, inputs, and clock for the Separator range-check pilot."""

from datetime import datetime, timezone
from hashlib import file_digest
import json
import os
from pathlib import Path
import shutil
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime

ROOT = Path(__file__).resolve().parents[1]
LANE1 = ROOT.with_name("NoitaEyePuzzle")
OUT = ROOT / "results/rangecheck_2124_20261130"
WORK = OUT / "generated"
ARCHIVE = LANE1 / "results/twotiergate_2103_20261130"
WIDTH = [8, 16]
CAP = 30
WORKERS = 2
MEMORY = 5 << 30
SIZES = {"EN1": 8, "EN2": 13, "FI1": 10, "FI2": 16}
PLANTS = tuple(SIZES)
CONTROLS = (*[f"{name}-shuffle" for name in PLANTS], "2100-W4")
REPORT_ONLY = ("2121-EN1-branch", "2121-FI1-branch")
STAGES = (1800, 3600, 4500)
RESERVE = 180
SEEDS = {
    "plants": "rc2124/20261130/plants/v1",
    "known": "rc2124/20261130/known/v1",
    "sample": "rc2124/20261130/bank/v1",
    "pilot_shuffles": "rc2124/20261130/pilot-shuffles/v1",
    "eye_shuffles": "rc2124/20261130/eye-shuffles/v1",
}
EYE = "data/derived/trigrams.csv"


def awake():
    return clock_gettime(CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    with temp.open("w") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    temp.replace(path)


def pin(path, base=ROOT):
    with path.open("rb") as stream:
        sha = file_digest(stream, "sha256").hexdigest()
        count = os.fstat(stream.fileno()).st_size
    return dict(path=str(path.relative_to(base) if path.is_relative_to(base) else path),
                bytes=count, sha256=sha)


def verified(spec, base=ROOT):
    path = base / spec["path"]
    result = pin(path, base)
    if result != spec:
        raise ValueError(f"Pin mismatch for {path}")
    return path


def json_at(spec, base=ROOT):
    return read(verified(spec, base))


def free_disk():
    free = shutil.disk_usage(ROOT).free
    if free < 6 << 30:
        raise OSError(f"Only {free} bytes free before launch")
    return free


def environment():
    cache = str(WORK / "tmp")
    Path(cache).mkdir(parents=True, exist_ok=True)
    for name in ("TMPDIR", "TEMP", "TMP", "XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX"):
        os.environ[name] = cache
    os.environ.update(PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0",
                      VECLIB_MAXIMUM_THREADS="1", UV_THREADPOOL_SIZE="1")
    for library in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{library}_NUM_THREADS"] = "1"
    sys.dont_write_bytecode = True


def load_archive():
    """Verify the full 2103 freeze and refuse lane-local substitutes."""
    outer = read(ARCHIVE / "FREEZE.json")
    freeze = json_at(outer["hash_receipt"], LANE1)
    protocol = json_at(freeze["protocol"], LANE1)
    assert protocol["id"] == "tg2103-v1" and protocol["workers"] == WORKERS
    assert protocol["sizes"] == list(range(WIDTH[0], WIDTH[1] + 1))
    assert protocol["tier1"]["width"] == WIDTH and protocol["tier1"]["cap"] == CAP
    for spec in [*protocol["source"], *protocol["builds"], protocol["backend"],
                 protocol["portfolio"], protocol["eye_contract"], protocol["archived_oracle"]]:
        verified(spec, LANE1)
    import importlib.util
    assert str(importlib.util.find_spec("pysolvers").origin) == protocol["backend"]["path"]
    sys.path.insert(0, str(LANE1 / "scripts"))
    return protocol


def audit_imports(protocol):
    pinned = {LANE1 / spec["path"] for spec in protocol["source"]}
    shared = {Path(module.__file__).resolve() for module in tuple(sys.modules.values())
              if getattr(module, "__file__", None)
              and Path(module.__file__).resolve().is_relative_to(LANE1 / "scripts")}
    assert shared <= pinned, sorted(map(str, shared - pinned))
    return sorted(str(path.relative_to(LANE1)) for path in shared)


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    elapsed = awake() - start["start_awake"]
    receipt = dict(utc=utc(), awake_s=round(elapsed, 3),
                   remaining_awake_s=round(start["hard_awake_seconds"] - elapsed, 3), **fields)
    write(OUT / f"{name}.json", receipt)
    print(name, receipt.get("status"), receipt["awake_s"], flush=True)
    return receipt


def begin(number):
    start = read(OUT / "START.json")
    now = awake()
    deadline = min(start["start_awake"] + start["hard_awake_seconds"] - RESERVE,
                   now + STAGES[number])
    if now >= deadline:
        raise TimeoutError("No awake time remains for the stage")
    checkpoint(f"STAGE{number}_START", status="RUNNING",
               free_bytes=free_disk(), deadline_awake=deadline)
    return deadline


def check(deadline):
    if awake() >= deadline:
        raise TimeoutError("Stage awake deadline reached")
