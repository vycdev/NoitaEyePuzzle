"""Redirect the pinned hand-off worker to the step 1787 workspace."""

import sys

from ft1578_runtime import ROOT
import ho1783_worker as frozen


if __name__ == "__main__":
    frozen.WORK = ROOT / "generated/jointrepair_1787"
    frozen.ASSETS = frozen.WORK / "assets"
    frozen.main(*sys.argv[1:])
