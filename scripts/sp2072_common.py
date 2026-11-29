"""Repository-local clock, files and subprocess limits for step 2072."""

from contextlib import ExitStack, contextmanager
from unittest.mock import patch
import subprocess

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/supportclock_2072_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
PREVIOUS = ROOT / "results/spaceclock_2071_20261129"
RESERVE = 150


def remaining():
    start = read(OUT / "START.json")
    return start["uptime_s"] + start["hard_awake_s"] - awake()


def check():
    if remaining() <= RESERVE:
        raise TimeoutError("Measured awake deadline reached its closeout reserve")


def checkpoint(name, **details):
    start = read(OUT / "START.json")
    value = dict(utc=utc(), awake_s=round(awake() - start["uptime_s"], 3), **details)
    write(OUT / f"{name}.json", value)
    print(name, value["awake_s"], details.get("status", ""), flush=True)
    return value


def enter(name):
    check()
    environment(WORK / "tmp")
    return checkpoint(f"{name}_START", status="RUNNING", free_bytes=free_disk(),
                      remaining_awake_s=round(remaining(), 3))


def run(command, timeout=300, **kwargs):
    check()
    free_disk()
    return subprocess.run(command, cwd=ROOT, check=True,
                          timeout=min(timeout, remaining() - RESERVE), **kwargs)


@contextmanager
def historical_programs():
    """Reuse the 2071 drivers with all writable paths redirected to this run."""
    import sc2071_build
    import sc2071_est
    import sc2071_force

    with ExitStack() as stack:
        for module in (sc2071_build, sc2071_est, sc2071_force):
            stack.enter_context(patch.multiple(module, BUILD=BUILD, run=run))
        stack.enter_context(patch.multiple(sc2071_build, enter=lambda _: check(), check=check,
                                          checkpoint=checkpoint, deadline=lambda: awake() + remaining()))
        stack.enter_context(patch.multiple(sc2071_est, check=check))
        stack.enter_context(patch.multiple(sc2071_force, BINARY=BUILD / "sc2071-force"))
        yield


def previous_design():
    archived = read(PREVIOUS / "ESTIMATOR_DESIGN.json")
    for tag, sheet in archived["sheets"].items():
        trace = read(ROOT / verify(sheet["trace"])["path"])
        yield tag, sheet, trace
