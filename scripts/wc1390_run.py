"""Word crib pilot for synthetic L1249 card puzzles."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
BULK = ROOT / "generated/wc1390"
RECEIPTS = ROOT / "results/wordcrib_1390_20261117"
FG_RECEIPTS = ROOT / "results/fairgate_1386_20261117"
LANE1 = ROOT.parent / "NoitaEyePuzzle"

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[var] = "1"
os.environ.update(TMPDIR=str(BULK / "tmp"), XDG_CACHE_HOME=str(BULK / "cache"),
                  CLANG_MODULE_CACHE_PATH=str(BULK / "cache/clang"))

def load(path):
    return json.loads(path.read_text())

def save(path, value):
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(path)

def digest(path):
    with path.open("rb") as stream:
        sha = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"path": str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
            "bytes": path.stat().st_size, "sha256": sha}

def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)

def stamp(stage):
    start = load(RECEIPTS / "START.json")
    elapsed = awake() - start["conservative_start_macos_uptime_seconds"]
    row = {"stage": stage, "awake_seconds": elapsed,
           "utc": dt.datetime.now(dt.timezone.utc).isoformat()}
    with (RECEIPTS / "CLOCK.jsonl").open("a") as clock:
        clock.write(json.dumps(row) + "\n")
    if elapsed >= start["awake_budget_seconds"]:
        raise TimeoutError(stage)
    return row

def available():
    start = load(RECEIPTS / "START.json")
    return start["awake_budget_seconds"] - (awake() - start["conservative_start_macos_uptime_seconds"])

def binary():
    expected = load(FG_RECEIPTS / "GATE_FREEZE.json")["binary"]
    path = LANE1 / expected["path"]
    actual = digest(path)
    assert all(actual[k] == expected[k] for k in ("sha256", "bytes")), actual
    local = BULK / "frozen_refill"
    if not local.exists():
        shutil.copyfile(path, local)
        local.chmod(0o755)
    assert digest(local)["sha256"] == expected["sha256"]
    return local

def native(path, tag, timeout, *, executable=None, flags=(), allow_timeout=False):
    remaining = available()
    if remaining <= 0:
        raise TimeoutError("Measured awake-time limit")
    out = BULK / f"{tag}.json"
    args = [str(executable or binary()), str(path), str(out), *flags]
    before = awake()
    with (BULK / "tmp" / f"{tag}.log").open("w") as log:
        try:
            done = subprocess.run(args, stdout=log, stderr=subprocess.STDOUT,
                                  timeout=min(timeout, remaining), check=False)
        except subprocess.TimeoutExpired:
            if not allow_timeout or timeout > remaining:
                raise
            done = None
    if done is not None and done.returncode:
        raise RuntimeError((tag, done.returncode, (BULK / "tmp" / f"{tag}.log").read_text()))
    outputs = [digest(p) for p in sorted(BULK.glob(out.name + "*"))]
    return out, {"args": args, "seconds": awake() - before, "input": digest(path),
                 "outputs": outputs, "watchdog_timeout": done is None}
