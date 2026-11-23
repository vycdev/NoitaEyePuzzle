"""Run the unchanged step 1619 prefix arm with a task-local environment."""

from pathlib import Path
import sys

from br1619_prefix import search
import lg1603_runtime as watchdog
from fm1577_common import ROOT

WORK = ROOT / "generated/singleton770_1652"


if __name__ == "__main__":
    output, stop, cap, packet = sys.argv[1:]
    watchdog.WORK = WORK
    watchdog.configure_worker()
    search(Path(output), float(stop), float(cap), Path(packet), None)
