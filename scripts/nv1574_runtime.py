"""Run the frozen Mac watchdog inside the NAMEVOTE83 workspace."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "generated/nv1574"
OUT = ROOT / "results/namevote83_1574_20261121"
sys.path.insert(0, str(WORK / "frozen"))

import ck1571_runtime as runtime

runtime.ROOT, runtime.WORK, runtime.OUT = ROOT, WORK, OUT
runtime.setup()

CAP, CEILING = runtime.CAP, runtime.CEILING
CLOSEOUT, PYTHON = runtime.CLOSEOUT, runtime.PYTHON
awake, child, remaining, stamp = runtime.awake, runtime.child, runtime.remaining, runtime.stamp
