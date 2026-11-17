"""Task-local storage and awake-time clock for synthetic word-crib experiments."""
import datetime as dt
import os
import time

import wc1390_run as old

ROOT = old.ROOT
BULK = ROOT / "generated/cr1391"
RECEIPTS = ROOT / "results/cribrecall_1391_20261117"
COPY = ROOT / "generated/pc1372_copy"
load, save, digest = old.load, old.save, old.digest

# Reuse the pinned adapters while routing their writes to this task.
old.BULK = BULK
old.RECEIPTS = RECEIPTS
for name in ("tmp", "cache"):
    (BULK / name).mkdir(parents=True, exist_ok=True)
for key in ("TMPDIR", "TMP", "TEMP"):
    os.environ[key] = str(BULK / "tmp")
os.environ.update(XDG_CACHE_HOME=str(BULK / "cache"), PYTHONPYCACHEPREFIX=str(BULK / "cache/py"),
                  CLANG_MODULE_CACHE_PATH=str(BULK / "cache/clang"))
stamp, available, awake = old.stamp, old.available, old.awake


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def matches(path, pin):
    return path.is_file() and all(digest(path)[k] == pin[k] for k in ("bytes", "sha256"))


def check(path, pin):
    if not matches(path, pin):
        raise ValueError(f"Pin mismatch: {path}")
    return path
