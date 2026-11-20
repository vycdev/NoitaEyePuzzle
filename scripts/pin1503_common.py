"""Paths, clock, and frozen settings for step 1503."""
from pathlib import Path

import ag1502_common as prior
import hy1497_run as hybrid
import hy1497_watch as watch
from hy1497_io import pin, read, verify, write

OUT = Path("results/pinsolve38_1503_20261120")
WORK = OUT / "generated" / "pin1503"
AG = Path("results/agree38_1502_20261120")
PIN_CAP = 900
PIN_TEXT_CAP = 2000
SELECTOR_REVISION = "a7de58efc"
ENTRY_MIN = 135 * 60


def setup():
    watch.WORK, watch.OUT, watch.remaining = WORK, OUT, remaining
    hybrid.WORK, hybrid.OUT, hybrid.remaining = WORK, OUT, remaining
    watch.setup()


def remaining():
    return read(OUT / "START.json")["awake_clock"] + 14400 - watch.awake()


def stage(name, needed):
    checkpoint(name, status="START", required_seconds=needed)
    if remaining() < needed or watch.shutil.disk_usage(WORK).free < 6 * watch.GIB:
        raise RuntimeError(f"{name}: insufficient free disk or awake time")


def output(name):
    return hybrid.output(name)


def checkpoint(name, **fields):
    return watch.checkpoint(name, **fields)


def frozen_dependencies():
    freeze = AG / "FREEZE.json"
    assert prior.commit_bytes(SELECTOR_REVISION, freeze) == freeze.read_bytes()
    old = read(freeze)
    assert old["candidate"] == "shared"
    for field in ("assets", "scripts", "protocol_inputs"):
        for item in old[field]:
            verify(item)
    assert old["engine_revision"] == prior.ENGINE_REVISION
    engine, assets = prior.frozen_engine()
    assert engine == old["engine"] and assets == old["assets"]
    return old


def verify_freeze():
    path = OUT / "FREEZE.json"
    hybrid.published(path)
    data = read(path)
    for group in ("engine", "assets", "scripts", "protocol_inputs"):
        for item in data[group]:
            verify(item)
    frozen_dependencies()
    return data
