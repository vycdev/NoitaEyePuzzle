"""GUARD38 awake checkpoints, repository-local caches, and provenance."""
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import shutil
import time

ROOT = Path(__file__).resolve().parents[1]
GEN = ROOT / "generated/gd1404"
OUT = ROOT / "results/guard38_1404_20261118"
CAPS = (1200, 3600, 1800, 3600)

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[key] = "1"
for key, directory in (("TMPDIR", "tmp"), ("TMP", "tmp"), ("TEMP", "tmp"),
                       ("XDG_CACHE_HOME", "cache"), ("PIP_CACHE_DIR", "cache")):
    os.environ[key] = str(GEN / directory)


def read(path):
    return Path(path).read_text(encoding="utf-8")


def load(path):
    return json.loads(read(path))


def write(path, value):
    pending = path.with_suffix(path.suffix + ".tmp")
    pending.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    pending.replace(path)


def pin(path):
    path = Path(path)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return dict(path=str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path),
                bytes=path.stat().st_size, sha256=digest)


def verify(spec):
    path = ROOT / spec["path"]
    if pin(path) != spec:
        raise ValueError(f"Pin mismatch: {path}")
    return path


def clock(label, stage=None, *, begin=False, project_only=False):
    now = time.clock_gettime(time.CLOCK_UPTIME_RAW)
    start = load(OUT / "START.json")
    elapsed = now - start["start_awake"]
    free = shutil.disk_usage(ROOT).free
    fields = dict(label=label, utc=datetime.now(timezone.utc).isoformat(),
                  awake_seconds=elapsed, free_bytes=free)
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        stream.write(json.dumps(fields) + "\n")
    deadline = start["hard_awake_seconds"]
    if stage is not None and not project_only:
        path = OUT / f"STAGE{stage}_BEGIN.json"
        if begin and not path.exists():
            stage_deadline = min(deadline, elapsed + CAPS[stage])
            if stage == 0:
                stage_deadline = CAPS[0]
            write(path, dict(fields, deadline_awake_seconds=stage_deadline))
        deadline = load(path)["deadline_awake_seconds"]
    if elapsed >= deadline:
        raise TimeoutError(f"{label}: awake time {elapsed:.1f}s exceeded {deadline:.1f}s")
    if free < 6 * 1024**3:
        raise OSError(f"{label}: free disk {free} bytes below 6 GiB")
    return fields
