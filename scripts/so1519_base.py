"""Work paths, clock and single-child watchdog for STALLORDER29."""
from pathlib import Path

import sp1515_run as prior

ROOT = prior.ROOT
WORK = ROOT / "generated/so1519"
OUT = ROOT / "results/stallorder29_1519_20261120"
PYTHON = prior.PYTHON
GIB = prior.GIB
CAP = prior.CAP
TEXT_CAP = prior.TEXT_CAP
MINIMUM = prior.MINIMUM
LIMIT = prior.LIMIT
LB = prior.LB
awake, read, write, pin, verify = prior.awake, prior.read, prior.write, prior.pin, prior.verify


def setup():
    prior.WORK, prior.OUT = WORK, OUT
    prior.configure()
    for name in ("tmp", "cache", "native", "solver/scripts"):
        (WORK / name).mkdir(parents=True, exist_ok=True)


def child(directory, cap, command, *, cwd=ROOT):
    return prior.child(directory, cap, command, cwd=cwd)


checkpoint = prior.checkpoint
headroom = prior.headroom
elapsed = prior.elapsed
root_export = prior.root_export
