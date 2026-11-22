"""Use the pinned ending program with step 1619's private work directory."""

import runpy

from fm1577_common import ROOT
import lg1603_runtime as watchdog


def setup():
    watchdog.WORK = ROOT / "generated/br1619"
    watchdog.configure_worker()


if __name__ == "__main__":
    setup()
    runpy.run_path(str(ROOT / "scripts/lg1603_worker.py"), run_name="__main__")
