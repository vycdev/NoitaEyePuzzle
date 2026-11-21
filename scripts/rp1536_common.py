"""Paths and owned-child scheduling for the Noita practice row probe."""
import os

import mc1533_common as base

ROOT, SCRIPTS, PYTHON = base.ROOT, base.SCRIPTS, base.PYTHON
WORK = ROOT / "generated/rp1536"
OUT = ROOT / "results/rowprobe29_1536_20261121"
MANIFEST = WORK / "roots.json"
MISSES, HIT, NULL = base.MISSES, base.HIT, base.NULL
LABELS = (*MISSES, NULL, HIT)
GRADED = MISSES[1]
watch = base.watch
awake, read, write, pin = base.awake, base.read, base.write, base.pin
batch, job, checkpoint = base.batch, base.job, base.checkpoint
compact_timing = base.compact_timing


def output(name):
    return WORK / "outputs" / f"{name}.json"


def remaining():
    return watch.started() + 12_600 - awake()


def setup():
    os.chdir(ROOT)
    base.WORK, base.OUT = WORK, OUT
    base.remaining = watch.remaining = remaining
    watch.WORK, watch.OUT = WORK, OUT
    watch.terminate = base.terminate_owned
    watch.setup()
    for directory in ("retained", "assets"):
        (WORK / directory).mkdir(exist_ok=True)
