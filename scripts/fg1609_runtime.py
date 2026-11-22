"""Redirect the unmodified 1608 practice gate into the 1609 workspace."""
import os

import fg1608_runtime as frozen
from fm1577_common import ROOT, awake, read

WORK = ROOT / "generated/fg1609"
OUT = ROOT / "results/freshgate770b_1609_20261122"


def configure():
    """Set paths and stage deadlines before importing a frozen entry point."""
    frozen.WORK, frozen.OUT = WORK, OUT
    start = read(OUT / "START.json")["start_awake"]
    stage_deadline = float(os.environ["FG1609_STAGE_DEADLINE"])
    stop = min(stage_deadline, start + frozen.LIMIT - frozen.RESERVE)
    frozen.RESERVE = frozen.LIMIT - (stop - start)
    frozen.RUNG_640_LIMIT = min(frozen.RUNG_640_LIMIT, stop - start)
    frozen.watchdog.WORK, frozen.watchdog.OUT = WORK, OUT
    if awake() >= stop:
        raise TimeoutError("Measured-awake stage deadline reached")
